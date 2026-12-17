const form = document.getElementById("solve-form");
const instance = document.getElementById("instance");
const routeChoice = document.getElementById("route-choice");
const button = document.getElementById("submit");
const compareButton = document.getElementById("compare");
const comparison = document.getElementById("comparison");

const comparisonSettings = document.getElementById("comparison-settings");
const stats = document.getElementById("stats");
const schedule = document.getElementById("schedule");
const routeDetail = document.getElementById("route-detail");
const fleetList = document.getElementById("fleet-list");
const activeRouteColor = "#E45D43";

const noticeIcons = {
    info: "M12 11v6 M12 7v.4",
    success: "M7 12l3 3 7-7",
    warning: "M12 7v6 M12 17v.4",
    error: "M8.5 8.5l7 7 M15.5 8.5l-7 7"
};

function setStatus(element, message, kind = "info") {
    element.replaceChildren();
    if (!message) return;
    element.dataset.notice = kind;
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.setAttribute("viewBox", "0 0 24 24");
    icon.setAttribute("aria-hidden", "true");
    icon.innerHTML = '<circle cx="12" cy="12" r="9.5"/><path d="' + noticeIcons[kind] + '"/>';
    element.append(icon, document.createTextNode(message));
}
function notify(message, kind = "info") {
    const stack = document.getElementById("toast-stack");
    stack.querySelector('[data-notice="' + kind + '"]')?.remove();
    const card = document.createElement("div");
    card.className = "route-toast";
    card.setAttribute("role", kind === "error" ? "alert" : "status");
    setStatus(card, message, kind);
    const close = document.createElement("button");
    close.type = "button";
    close.setAttribute("aria-label", "Zatvori obavijest");
    close.textContent = "×";
    close.onclick = () => card.remove();
    const timer = document.createElement("span");
    timer.className = "toast-time";
    timer.addEventListener("animationend", () => card.remove());
    card.append(close, timer);
    stack.prepend(card);
}

let map;
let result;
let mapRequest = 0;
let geometryRequest;
const roadGeometries = new Map();

function formatTime(minutes) {
    const total = Math.round(minutes);
    const hours = String(Math.floor(total / 60)).padStart(2, "0");
    return hours + ":" + String(total % 60).padStart(2, "0");
}

function number(value) {
    return new Intl.NumberFormat("de-DE", { maximumFractionDigits: 2 }).format(value);
}

const statIcons = {
    markets: "building-storefront", vehicles: "truck",
    distance: "arrow-trending-up", cost: "banknotes"
};

function iconImage(name, className = "") {
    const icon = document.createElement("img");
    icon.src = "/ui/icons/" + name + ".svg";
    icon.alt = "";
    icon.className = className;
    return icon;
}

function mapPin(kind, highlighted = false, order = null) {
    const depot = kind === "depot";
    const size = depot ? 32 : highlighted ? 29 : 25;
    const marker = document.createElement("span");
    marker.className = "map-pin map-pin--" + (depot ? "depot" : highlighted ? "selected" : "muted");
    marker.append(iconImage(depot ? "building-office-2" : "building-storefront"));
    if (order !== null) {
        const badge = document.createElement("span");
        badge.className = "map-pin-order";
        badge.textContent = order;
        marker.append(badge);
    }
    return L.divIcon({
        className: "route-marker", html: marker, iconSize: [size, size],
        iconAnchor: [size / 2, size / 2], tooltipAnchor: [size / 2, 0]
    });
}

function addStat(label, value, kind, detail = "") {
    const stat = document.createElement("div");
    stat.className = "stat stat-" + kind;
    const caption = document.createElement("span");
    caption.textContent = label;
    const amount = document.createElement("strong");
    amount.textContent = value;
    stat.append(iconImage(statIcons[kind], "stat-icon"), caption, amount);
    if (detail) {
        const note = document.createElement("small");
        note.textContent = detail;
        stat.append(note);
    }
    stats.append(stat);
}

function vehicleLabel(type) {
    return {van: "Kombi", truck: "Kamion"}[type] ?? type;
}

function showFleet(routes) {
    fleetList.replaceChildren();
    let count = document.getElementById("fleet-count");
    if (!count) {
        count = document.createElement("span");
        count.id = "fleet-count";
        document.querySelector("#fleet-panel .panel-heading").append(count);
    }
    count.textContent = routes.length + (routes.length === 1 ? " vozilo" : " vozila");

    routes.forEach((route, index) => {
        const card = document.createElement("button");
        card.type = "button";
        card.className = "vehicle-card";
        const photo = document.createElement("span");
        if (result.family) {
            photo.className = "vehicle-icon";
            photo.append(iconImage("truck"));
        } else {
            photo.className = "vehicle-photo " + route.vehicle_type;
        }

        const copy = document.createElement("span");
        copy.className = "vehicle-copy";
        const title = document.createElement("strong");
        title.textContent = vehicleLabel(route.vehicle_type) + " · Ruta " + (index + 1);
        const detail = document.createElement("span");
        const distance = route.distance_km ?? route.distance;
        detail.textContent = "Posjete: " + route.schedule.length + " · " +
            formatMetric(distance) + (result.family ? "" : " km");
        copy.append(title, detail);

        if (!result.family && Number.isFinite(route.load_kg)) {
            const capacity = route.capacity_kg ?? (route.vehicle_type === "van" ? 1300 : 6500);
            const percent = route.load_kg / capacity * 100;
            const row = document.createElement("span");
            row.className = "capacity";
            const bar = document.createElement("progress");
            bar.max = 100;
            bar.value = percent;
            bar.setAttribute("aria-label", "Iskorištenost kapaciteta");
            if (percent > 90) bar.className = "high";
            row.append(bar, Math.round(percent) + "%");
            const weight = document.createElement("span");
            weight.textContent = route.load_kg.toLocaleString("de-DE") + " / " +
                capacity.toLocaleString("de-DE") + " kg";
            copy.append(row, weight);
        }

        card.append(photo, copy);
        card.onclick = function () {
            routeChoice.value = String(index);
            showRoute();
        };
        fleetList.append(card);
    });
}

const mapPanel = document.getElementById("route-map");
const singleButton = document.getElementById("single-route");
const allButton = document.getElementById("all-routes");
const expandButton = document.getElementById("expand-map");
const progressText = document.getElementById("map-progress");
let allRoutes = false;
let bounds;
let planar = false;
let layers;

function centerMap() {
    if (map && bounds) map.fitBounds(bounds.pad(.08), {maxZoom: planar ? 7 : 15});
}

function prepareMap(usePlane) {
    if (typeof L === "undefined") {
        document.getElementById("map").textContent = "Mapa nije učitana. Provjeri internet vezu.";
        return false;
    }
    if (map && planar === usePlane) {
        map.closePopup();
        layers.clearLayers();
        return true;
    }
    if (map) map.remove();
    planar = usePlane;
    map = L.map("map", planar ? {crs: L.CRS.Simple, minZoom: -5} : {});
    map.attributionControl.setPrefix(false);
    if (!planar) {
        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            attribution: '&copy; OpenStreetMap contributors · ODbL', maxZoom: 19
        }).addTo(map);
    }
    layers = L.layerGroup().addTo(map);
    return true;
}

function stopPopup(stop, index) {
    const box = document.createElement("div");
    box.className = "stop-info";
    const title = document.createElement("strong");
    title.textContent = stop.name;
    box.append(title);
    function row(label, value) {
        const line = document.createElement("div");
        const time = document.createElement("b");
        time.textContent = value;
        line.append(label, time);
        box.append(line);
    }
    const time = planar ? number : formatTime;
    row("Dolazak", time(stop.arrival_minutes));
    row("Istovar", time(stop.unloading_start_minutes) + " do " + time(stop.departure_minutes));
    const tag = document.createElement("span");
    tag.textContent = "Ruta " + (index + 1);
    box.append(tag);
    return box;
}

async function roadShape(plan, route, signal) {
    const custom = plan.instance === "custom";
    const options = {signal};
    let url = "/api/custom/road-geometry";
    if (custom) {
        const points = [plan.depot, ...route.schedule, plan.depot];
        options.method = "POST";
        options.headers = {"Content-Type": "application/json"};
        options.body = JSON.stringify(points.map(p => ({latitude: p.latitude, longitude: p.longitude})));
    } else {
        url = "/api/road-geometry?" + new URLSearchParams({
            instance: plan.instance, stops: route.stops.join(",")
        });
    }
    const key = url + (options.body || "");
    if (!roadGeometries.has(key)) {
        const response = await fetch(url, options);
        if (!response.ok) throw new Error("Road geometry unavailable");
        const geometry = await response.json();
        if (geometry.type !== "LineString" || !geometry.coordinates.length) throw new Error("Invalid geometry");
        if (roadGeometries.size >= 150) roadGeometries.delete(roadGeometries.keys().next().value);
        roadGeometries.set(key, geometry.coordinates.map(([lon, lat]) => [lat, lon]));
    }
    return roadGeometries.get(key);
}

async function drawMap() {
    const request = ++mapRequest;
    if (geometryRequest) geometryRequest.abort();
    const controller = new AbortController();
    geometryRequest = controller;
    const plan = result;
    if (!prepareMap(Boolean(plan.family))) return;
    const selected = Number(routeChoice.value);
    singleButton.disabled = allButton.disabled = false;
    singleButton.setAttribute("aria-pressed", String(!allRoutes));
    allButton.setAttribute("aria-pressed", String(allRoutes));
    const point = p => planar ? [p.y, p.x] : [p.latitude, p.longitude];
    const depot = point(plan.depot);
    bounds = L.latLngBounds([depot]);
    const indexes = [selected];

    plan.routes.forEach((route, i) => {
        const active = i === selected;
        if (allRoutes && !active) indexes.push(i);
        route.schedule.forEach((stop, j) => {
            const pos = point(stop);
            if (active || allRoutes) bounds.extend(pos);
            const marker = L.marker(pos, {
                icon: mapPin("market", active, active ? j + 1 : null),
                zIndexOffset: active ? 1000 : 0, title: stop.name
            });
            marker.bindPopup(stopPopup(stop, i), {offset: [0, -12]}).addTo(layers);
        });
    });
    L.marker(depot, {icon: mapPin("depot"), zIndexOffset: 2000, title: "Depo"})
        .bindPopup("Depo").addTo(layers);
    centerMap();
    let failed = 0;
    let activeLine;
    let outline;
    progressText.textContent = "";
    for (const i of indexes) {
        const route = plan.routes[i];
        const active = i === selected;
        const color = active ? activeRouteColor : "hsl(" + (135 + i * 137.5) % 360 + ", 53%, 37%)";
        try {
            const points = planar ? [depot, ...route.schedule.map(point), depot]
                : await roadShape(plan, route, controller.signal);
            if (request !== mapRequest) return;
            if (active) {
                outline = L.polyline(points, {weight: 8, color: "#fffdf9", interactive: false}).addTo(layers);
            }
            const line = L.polyline(points, {color, weight: active ? 5 : 4, opacity: active ? 1 : .83});
            line.addTo(layers).on("click", () => {
                if (button.disabled || active) return;
                routeChoice.value = String(i);
                showRoute();
            });
            line.bindTooltip("Ruta " + (i + 1));
            bounds.extend(line.getBounds());
            if (active) activeLine = line;
            if (activeLine) {
                outline.bringToFront();
                activeLine.bringToFront();
            }
        } catch (error) {
            if (request !== mapRequest) return;
            failed++;
        }
        progressText.textContent = "Prikazano ruta: " + (indexes.indexOf(i) + 1 - failed) + " / " + indexes.length;
    }
    centerMap();
    if (failed) {
        notify("Nedostupne cestovne putanje: " + failed + ". Raspored dostave je i dalje dostupan.", "warning");
    }
}

function setMode(showAll) {
    if (!result || button.disabled) return;
    allRoutes = showAll;
    drawMap();
}

function expandMap() {
    const expanded = mapPanel.classList.toggle("expanded");
    expandButton.setAttribute("aria-expanded", String(expanded));
    expandButton.title = expanded ? "Smanji mapu" : "Preko cijelog ekrana";
    expandButton.setAttribute("aria-label", expandButton.title);
    if (map) {
        map.invalidateSize();
        centerMap();
    }
}
singleButton.onclick = () => setMode(false);
allButton.onclick = () => setMode(true);
document.getElementById("center-map").onclick = centerMap;
expandButton.onclick = expandMap;
document.addEventListener("keydown", event => {
    if (event.key === "Escape" && mapPanel.classList.contains("expanded")) expandMap();
});
if (prepareMap(false)) {
    bounds = L.latLngBounds([[42.55, 15.72], [45.28, 19.65]]);
    centerMap();
}

const waitButton = document.getElementById("toggle-wait");
waitButton.onclick = function () {
    const panel = document.getElementById("delivery-schedule");
    const hidden = panel.classList.toggle("hide-wait");
    waitButton.setAttribute("aria-pressed", String(!hidden));
};

function showSchedule(route, benchmark) {
    const time = benchmark ? number : formatTime;
    const start = route.start_minutes ?? route.start_time;
    const end = route.return_minutes ?? route.return_time;
    const unit = benchmark ? "" : " min";
    let totalWait = 0;
    schedule.replaceChildren();
    schedule.closest(".table-wrap").scrollTop = 0;

    for (const [index, stop] of route.schedule.entries()) {
        const row = schedule.insertRow();
        const location = row.insertCell();
        location.dataset.order = index + 1;
        location.textContent = stop.name;
        row.insertCell().textContent = time(stop.arrival_minutes);
        row.insertCell().textContent = stop.window_minutes.map(time).join(" do ");

        const wait = Math.max(0, stop.unloading_start_minutes - stop.arrival_minutes);
        totalWait += wait;
        const cell = row.insertCell();
        cell.className = "wait";
        const value = benchmark ? number(wait) : Math.round(wait);
        if (wait > 0) {
            const badge = document.createElement("mark");
            badge.textContent = value == 0 ? (benchmark ? "< 0,01" : "< 1 min") : value + unit;
            cell.append(badge);
        } else {
            cell.textContent = "0" + unit;
        }
        row.insertCell().textContent = time(stop.unloading_start_minutes);
        row.insertCell().textContent = time(stop.departure_minutes);
    }

    const minutes = Math.round(end - start);
    let duration = Math.floor(minutes / 60) + " h " + minutes % 60 + " min";
    if (minutes < 60) duration = minutes + " min";
    if (benchmark) duration = number(end - start);
    const waitText = benchmark ? number(totalWait) :
        (totalWait > 0 && totalWait < 0.5 ? "< 1 min" : Math.round(totalWait) + unit);
    document.getElementById("departure-time").textContent = time(start);
    document.getElementById("return-time").textContent = time(end);
    document.getElementById("trip-duration").textContent = duration;
    document.getElementById("wait-total").textContent = waitText;
    routeDetail.hidden = false;
}

function showRoute() {
    const selected = Number(routeChoice.value);
    const route = result.routes[selected];
    for (let index = 0; index < fleetList.children.length; index++) {
        fleetList.children[index].setAttribute("aria-pressed", String(index === selected));
    }
    const activeCard = fleetList.children[selected];
    if (activeCard) {
        const top = activeCard.getBoundingClientRect().top - fleetList.getBoundingClientRect().top;
        if (top < 0 || top + activeCard.offsetHeight > fleetList.clientHeight) {
            fleetList.scrollTop += top;
        }
    }
    showSchedule(route, Boolean(result.family));
    drawMap();
}

function showResult(data) {
    mainPanel.classList.remove("before-plan","benchmark-preview");
    map?.invalidateSize({animate:false});
    for (const route of data.routes) {
        for (const stop of route.schedule) stop.name = stop.name?.replace(/ *[\u2013\u2014] */g, ", ");
    }
    result = data;
    allRoutes = false;
    const distance = data.routes.reduce((total, route) => total + (route.distance_km ?? route.distance), 0);
    const stops = data.routes.reduce((total, route) => total + route.schedule.length, 0);
    const counts = {};
    for (const route of data.routes) {
        const label = vehicleLabel(route.vehicle_type);
        counts[label] = (counts[label] ?? 0) + 1;
    }
    const breakdown = Object.entries(counts).map(([label, count]) => label + ": " + count);

    if (!stats) throw new Error("Missing HTML element #stats");
    stats.replaceChildren();
    addStat("Lokacije za dostavu", stops, "markets");
    addStat("Korištena vozila", data.routes.length, "vehicles", breakdown.join(" · "));
    addStat(data.family ? "Ukupna udaljenost" : "Ukupna kilometraža",
        number(distance) + (data.family ? "" : " km"), "distance");
    if (data.objective_kind === "distance") {
        addStat("Provjera plana", data.feasible ? "Dopustivo" : "Nedopustivo", "cost");
    } else {
        addStat("Ukupni trošak", number(data.total_cost_bam ?? data.objective) + (data.family ? "" : " KM"), "cost");
    }
    showFleet(data.routes);
    if (!routeChoice) throw new Error("Missing HTML element #route-choice");
    routeChoice.replaceChildren();
    data.routes.forEach((route, index) => {
        const type = {van: "kombi", truck: "kamion"}[route.vehicle_type] ?? route.vehicle_type;
        routeChoice.add(new Option("Ruta " + (index + 1) + " · " + type, index));
    });
    routeChoice.disabled = false;
    showRoute();
}

async function requestPlan(choice, algorithm, seed, budget) {
    const benchmark = choice !== "small" && choice !== "large";
    const params = new URLSearchParams({algorithm, seed, budget});
    if (!benchmark) params.set("instance", choice);
    const endpoint = benchmark ? "/api/benchmarks/" + encodeURIComponent(choice) + "/solve" : "/api/solve";
    const response = await fetch(endpoint + "?" + params);
    if (!response.ok) throw new Error("HTTP " + response.status);
    return response.json();
}

function formatMetric(value) {
    return new Intl.NumberFormat("de-DE", {minimumFractionDigits:2, maximumFractionDigits:2}).format(value);
}

function comparePlans(first, second) {
    if (!first.feasible && !second.feasible) return [0, "Nijedan plan nije dopustiv."];
    if (!first.feasible || !second.feasible) {
        return [first.feasible ? 1 : 2, "Samo jedan plan je dopustiv."];
    }

    const useDistance = first.objective_kind === "distance";
    const vehicles = first.routes.length - second.routes.length;
    if (useDistance && vehicles !== 0) {
        return [vehicles < 0 ? 1 : 2, "Razlika u broju vozila · " + Math.abs(vehicles)];
    }

    const a = Math.round((first.total_cost_bam ?? first.objective) * 100);
    const b = Math.round((second.total_cost_bam ?? second.objective) * 100);
    if (a === b) return [0, "Jednak rezultat na dvije decimale"];
    const difference = Math.abs(a - b);
    const percent = formatMetric(100 * difference / Math.max(a, b));
    const metric = useDistance ? "udaljenosti" : "trošku";
    const unit = first.family ? "" : " KM";
    return [a < b ? 1 : 2, "Razlika u " + metric + " · " +
        formatMetric(difference / 100) + unit + " (" + percent + " %)"];
}

function showComparison(first, second, label, seed, budget) {
    const [winner, summary] = comparePlans(first, second);
    comparisonSettings.textContent = label + " · Seed " + seed + " · " + budget + " ocjena po algoritmu";
    document.getElementById("plan-gap").textContent = summary;
    const cards = comparison.querySelectorAll("article");

    function selectPlan(index) {
        cards.forEach((card, i) => {
            const control = card.querySelector("button");
            control.setAttribute("aria-pressed", String(index === i));
            control.textContent = index === i ? "Na mapi" : "Prikaži rute";
        });
        showResult(index === 0 ? first : second);
    }

    [first, second].forEach((plan, index) => {
        const card = cards[index];
        const byDistance = plan.objective_kind === "distance";
        let distance = 0;
        for (const route of plan.routes) distance += route.distance_km ?? route.distance;
        const badge = card.querySelector(".best");
        badge.hidden = winner !== index + 1;
        badge.textContent = !first.feasible || !second.feasible ? "Dopustiv plan" :
            byDistance ? "Bolji rezultat" : "Niži trošak";
        card.querySelector(".metric").textContent = byDistance ? "Ukupna udaljenost" : "Ukupni trošak";
        card.querySelector("strong").textContent = formatMetric(plan.total_cost_bam ?? plan.objective)
            + (plan.family ? "" : " KM");
        card.querySelector(".vehicles").textContent = "Vozila: " + plan.routes.length;
        card.querySelector(".length").textContent = byDistance ? "" :
            formatMetric(distance) + (plan.family ? " jedinica" : " km");
        const check = card.querySelector(".check");
        check.textContent = plan.feasible ? "✓ Dopustivo" : "Nedopustivo";
        check.classList.toggle("invalid", !plan.feasible);
        card.querySelector("button").onclick = () => selectPlan(index);
    });
    document.getElementById("close-plans").onclick = () => {
        comparison.hidden = true;
        compareButton.focus();
    };
    comparison.hidden = false;
    selectPlan(0);
}

const loader = document.getElementById("route-loader");

async function run(event) {
    event.preventDefault();
    const compare = event.submitter === compareButton;
    const choice = instance.value;
    const label = instance.selectedOptions[0].textContent;
    const seed = document.getElementById("seed").value;
    const budget = document.getElementById("budget").value;
    const algorithm = document.getElementById("algorithm").value;

    button.disabled = true;
    compareButton.disabled = true;
    routeChoice.disabled = true;
    comparison.hidden = true;
    mapRequest++;
    if (geometryRequest) geometryRequest.abort();

    document.getElementById("toast-stack").replaceChildren();
    const loadingTimer = setTimeout(() => {
        document.getElementById("loading-title").textContent = compare
            ? "Upoređujem algoritme…" : "Izračunavam rute…";
        document.getElementById("loading-detail").textContent = label + " · " +
            (compare ? "Simulirano kaljenje i tabu pretraga" :
                document.getElementById("algorithm").selectedOptions[0].textContent);
        loader.showModal();
    }, 180);
    try {
        if (choice === "custom") {
            const plans = await solveCustom(compare ? "both" : algorithm, seed, budget);
            if (compare) showComparison(plans[0], plans[1], label, seed, budget);
            else showResult(plans[0]);
        } else if (compare) {
            const first = await requestPlan(choice, "annealing", seed, budget);
            const second = await requestPlan(choice, "tabu", seed, budget);
            showComparison(first, second, label, seed, budget);
        } else {
            showResult(await requestPlan(choice, algorithm, seed, budget));
        }
        notify(result.feasible ? "Plan dostave je dopustiv." : "Plan ne zadovoljava sva ograničenja.",
            result.feasible ? "success" : "error");
    } catch (error) {
        console.error(error);
        const detail = error.message === "Failed to fetch"
            ? "Provjeri vezu sa serverom i pokušaj ponovo." : error.message;
        const incomplete = choice === "custom" && customPoints.length < 2;
        notify((incomplete ? "" : "Plan nije učitan. ") + detail +
            (result ? " Ispod je prethodni plan." : ""), incomplete ? "warning" : "error");
    } finally {
        clearTimeout(loadingTimer);
        if (loader.open) loader.close();
        button.disabled = false;
        compareButton.disabled = false;
        routeChoice.disabled = !result;
    }
}

const customEditor = document.getElementById("custom-editor");
const pointStatus = document.getElementById("point-status");
const marketFields = document.getElementById("market-fields");
const customPoints = [];
let editorMap;
let editorMarkers;

function refreshEditor() {
    document.getElementById("market-count").textContent = marketFields.children.length + " / 30";
    for (const [i, row] of Array.from(marketFields.children).entries()) {
        row.querySelector("legend").textContent = "Market " + (i + 1);
        row.querySelector("button").setAttribute("aria-label", "Obriši market " + (i + 1));
    }
    previewInstance();
    editorMarkers.clearLayers();
    for (let index = 0; index < customPoints.length; index++) {
        const point = customPoints[index];
        const text = index === 0 ? "Depo" : "Market " + index;
        const icon = index === 0 ? mapPin("depot") : mapPin("market", true, index);
        L.marker([point.latitude, point.longitude], {icon, title: text})
            .addTo(editorMarkers).bindTooltip(text);
    }
    setStatus(pointStatus, customPoints.length === 0
        ? "Klikni na mapu da postaviš depo."
        : "Depo je postavljen. Klikni na mapu da dodaš market (trenutno: " + (customPoints.length - 1) + ").");
}

function addMarketFields(index) {
    const row = document.createElement("fieldset");
    row.className = "market-fields";
    row.innerHTML = '<legend>Market ' + index + '</legend>'
        + '<label>Naziv<input data-field="name" maxlength="100" placeholder="Automatski"></label>'
        + '<label>Tip<select data-field="kind"><option value="super">Supermarket</option><option value="mini">Minimarket</option><option value="hyper">Hipermarket</option></select></label>'
        + '<label>Roba (kg)<input data-field="demand" type="number" min="1" placeholder="Automatski"></label>'
        + '<label>Istovar (min)<input data-field="service" type="number" min="1" max="1440" placeholder="Automatski"></label>'
        + '<label>Prijem od<input data-field="start" type="text" inputmode="numeric" maxlength="5" placeholder="HH:MM"></label>'
        + '<label>Prijem do<input data-field="end" type="text" inputmode="numeric" maxlength="5" placeholder="HH:MM"></label>'
        + '<label>Pristup<select data-field="access"><option value="">Prema tipu</option><option value="van">Kombi</option><option value="truck">Kamion</option><option value="both">Oba</option></select></label>';
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "remove-market";
    remove.title = "Obriši market";
    remove.onclick = () => {
        const position = Array.from(marketFields.children).indexOf(row);
        if (position < 0) return;
        customPoints.splice(position + 1, 1);
        row.remove();
        refreshEditor();
    };
    row.append(remove);
    marketFields.append(row);
    setupHours(row, row.querySelector('[data-field="start"]'), row.querySelector('[data-field="end"]'));
}

function hourError(a, b, required) {
    if (!required && !a && !b) return "";
    if (!a || !b) return required ? "Unesi oba vremena depoa." : "Unesi oba vremena ili ostavi oba prazna.";
    const valid = /^([01][0-9]|2[0-3]):[0-5][0-9]$/;
    if (!valid.test(a) || !valid.test(b)) return "Koristi format HH:MM, npr. 08:30.";
    return a >= b ? "Završetak mora biti poslije početka." : "";
}

function setupHours(group, start, end) {
    const note = document.createElement("small");
    note.className = "hour-error";
    note.setAttribute("role", "status");
    group.append(note);
    function check() {
        const message = hourError(start.value, end.value, start.required);
        note.textContent = message;
        end.setCustomValidity(message);
    }
    for (const input of [start, end]) {
        input.addEventListener("input", () => {
            if (/^[0-9]{3,4}$/.test(input.value)) {
                input.value = input.value.slice(0,2) + ":" + input.value.slice(2);
            }
            check();
        });
        input.addEventListener("blur", check);
    }
}

const depotOpenInput = document.getElementById("depot-start");
setupHours(depotOpenInput.closest(".fleet"), depotOpenInput, document.getElementById("depot-end"));

function showEditor() {
    const active = instance.value === "custom";
    customEditor.hidden = !active;
    customEditor.disabled = !active;
    if (!active) return;
    if (typeof L === "undefined") {
        setStatus(pointStatus, "Mapa nije dostupna. Provjeri internet vezu.", "warning");
        return;
    }
    if (!editorMap) {
        editorMap = L.map("editor-map").setView([43.86, 18.36], 11);
        editorMap.attributionControl.setPrefix(false);
        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            attribution: '&copy; OpenStreetMap contributors · ODbL',
            maxZoom: 19
        }).addTo(editorMap);
        editorMarkers = L.layerGroup().addTo(editorMap);
        editorMap.on("click", event => {
            if (customPoints.length >= 31) {
                setStatus(pointStatus, "Možeš dodati najviše 30 marketa.", "warning");
                return;
            }
            const {lat, lng} = event.latlng;
            customPoints.push({latitude: Number(lat.toFixed(6)), longitude: Number(lng.toFixed(6))});
            if (customPoints.length > 1) addMarketFields(customPoints.length - 1);
            refreshEditor();
        });
        document.getElementById("undo-point").addEventListener("click", () => {
            if (customPoints.length > 1) marketFields.lastElementChild.remove();
            customPoints.pop();
            refreshEditor();
        });
        document.getElementById("clear-points").addEventListener("click", () => {
            customPoints.length = 0;
            marketFields.replaceChildren();
            refreshEditor();
        });
    }
    editorMap.invalidateSize();
    refreshEditor();
}

function minutes(value) {
    const [hours, minute] = value.split(":").map(Number);
    return 60 * hours + minute;
}

function fleet(kind) {
    function value(key) {
        return Number(document.getElementById(kind + "-" + key).value);
    }
    return { count: value("count"), capacity_kg: value("capacity"),
        fixed_cost_bam: value("fixed"), cost_per_km_bam: value("km") };
}

function customPayload(algorithm, seed, budget) {
    if (customPoints.length < 2) throw new Error("Postavi depo i barem jedan market na mapu.");

    const markets = [];
    for (let index = 1; index < customPoints.length; index++) {
        const row = marketFields.children[index - 1];
        const field = key => row.querySelector('[data-field="' + key + '"]').value;
        const market = { ...customPoints[index], name: field("name"), kind: field("kind") };
        if (field("demand")) market.demand_kg = Number(field("demand"));
        if (field("service")) market.service_minutes = Number(field("service"));
        const start = field("start");
        const end = field("end");
        if (Boolean(start) !== Boolean(end)) {
            throw new Error("Za market " + index + " unesi oba vremena prijema ili oba ostavi prazna.");
        }
        if (start && end) market.window_minutes = [minutes(start), minutes(end)];
        const access = field("access");
        if (access) market.allowed_types = access === "both" ? ["van", "truck"] : [access];
        markets.push(market);
    }

    return { depot: customPoints[0], markets, van: fleet("van"), truck: fleet("truck"),
        depot_window_minutes: [
            minutes(document.getElementById("depot-start").value),
            minutes(document.getElementById("depot-end").value)
        ],
        algorithm, seed: Number(seed), budget: Number(budget) };
}

async function solveCustom(algorithm, seed, budget) {
    const payload = customPayload(algorithm, seed, budget);
    const response = await fetch("/api/custom/solve", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok || !data.feasible) {
        const detail = typeof data.detail === "string" ? data.detail : "Provjeri unesene podatke.";
        throw new Error(detail);
    }
    for (const plan of data.plans) {
        for (const route of plan.routes) {
            route.capacity_kg = payload[route.vehicle_type].capacity_kg;
        }
    }
    return data.plans;
}

const bingoPreview = {
  "small": {
    "points": [
      {
        "id": "depot",
        "name": "LDC Bingo Sarajevo",
        "longitude": 18.308334,
        "latitude": 43.879855
      },
      {
        "id": "bingo_001",
        "name": "TC Hadžići",
        "longitude": 18.212374,
        "latitude": 43.831424
      },
      {
        "id": "bingo_002",
        "name": "Hipermarket Grand Ilidža",
        "longitude": 18.311644,
        "latitude": 43.829145
      },
      {
        "id": "bingo_003",
        "name": "Supermarket Hrasnica",
        "longitude": 18.309611864699455,
        "latitude": 43.800052323188275
      },
      {
        "id": "bingo_004",
        "name": "Minimarket Dobrinja",
        "longitude": 18.352710649700708,
        "latitude": 43.82634669985086
      },
      {
        "id": "bingo_005",
        "name": "Minimarket Markale",
        "longitude": 18.424511620825857,
        "latitude": 43.85980723111993
      },
      {
        "id": "bingo_006",
        "name": "Hipermarket Otoka",
        "longitude": 18.36585867405175,
        "latitude": 43.84994308226787
      },
      {
        "id": "bingo_007",
        "name": "Hipermarket Ilijaš",
        "longitude": 18.265455002624233,
        "latitude": 43.962651506620674
      },
      {
        "id": "bingo_008",
        "name": "Maximarket Sarajevo, Alipašino",
        "longitude": 18.34853628435741,
        "latitude": 43.8438732545777
      },
      {
        "id": "bingo_009",
        "name": "Maximarket Ciglane",
        "longitude": 18.40974025235264,
        "latitude": 43.865503821041585
      },
      {
        "id": "bingo_010",
        "name": "Supermarket Grbavica",
        "longitude": 18.39165336077372,
        "latitude": 43.84974216020453
      },
      {
        "id": "bingo_011",
        "name": "Minimarket Centar Kranjčevićeva",
        "longitude": 18.403938501800233,
        "latitude": 43.85836524644128
      },
      {
        "id": "bingo_012",
        "name": "Minimarket Buća Potok",
        "longitude": 18.36594303643125,
        "latitude": 43.85533612139113
      },
      {
        "id": "bingo_013",
        "name": "Minimarket Hrasno",
        "longitude": 18.3851653947357,
        "latitude": 43.85037811043592
      },
      {
        "id": "bingo_014",
        "name": "Minimarket Boljakov Potok",
        "longitude": 18.345244398120496,
        "latitude": 43.852936824240395
      },
      {
        "id": "bingo_015",
        "name": "Minimarket Stup 2",
        "longitude": 18.33290787663464,
        "latitude": 43.84248465758971
      },
      {
        "id": "bingo_016",
        "name": "Hipermarket Kolodvorska",
        "longitude": 18.38932942487582,
        "latitude": 43.856790977772455
      },
      {
        "id": "bingo_017",
        "name": "Supermarket Tuzlanska Sarajevo",
        "longitude": 18.364961435339865,
        "latitude": 43.855516816610745
      },
      {
        "id": "bingo_018",
        "name": "Hipermarket Bare",
        "longitude": 18.402985412233406,
        "latitude": 43.87850772706548
      },
      {
        "id": "bingo_019",
        "name": "Hipermarket Vogošća",
        "longitude": 18.360309525746597,
        "latitude": 43.89689770627765
      },
      {
        "id": "bingo_020",
        "name": "Hipermarket BCC Sarajevo",
        "longitude": 18.35392277078567,
        "latitude": 43.850227963387475
      }
    ],
    "vehicles": {
      "van": {
        "count": 5,
        "capacity_kg": 1300,
        "fixed_cost_bam": 40,
        "cost_per_km_bam": 1.2
      },
      "truck": {
        "count": 6,
        "capacity_kg": 6500,
        "fixed_cost_bam": 70,
        "cost_per_km_bam": 1.7
      }
    }
  },
  "large": {
    "points": [
      {
        "id": "depot",
        "name": "LDC Bingo Sarajevo",
        "longitude": 18.308334,
        "latitude": 43.879855
      },
      {
        "id": "bingo_001",
        "name": "TC Hadžići",
        "longitude": 18.212374,
        "latitude": 43.831424
      },
      {
        "id": "bingo_002",
        "name": "Hipermarket Grand Ilidža",
        "longitude": 18.311644,
        "latitude": 43.829145
      },
      {
        "id": "bingo_003",
        "name": "Supermarket Hrasnica",
        "longitude": 18.309611864699455,
        "latitude": 43.800052323188275
      },
      {
        "id": "bingo_004",
        "name": "Minimarket Dobrinja",
        "longitude": 18.352710649700708,
        "latitude": 43.82634669985086
      },
      {
        "id": "bingo_005",
        "name": "Minimarket Markale",
        "longitude": 18.424511620825857,
        "latitude": 43.85980723111993
      },
      {
        "id": "bingo_006",
        "name": "Hipermarket Otoka",
        "longitude": 18.36585867405175,
        "latitude": 43.84994308226787
      },
      {
        "id": "bingo_007",
        "name": "Hipermarket Ilijaš",
        "longitude": 18.265455002624233,
        "latitude": 43.962651506620674
      },
      {
        "id": "bingo_008",
        "name": "Maximarket Sarajevo, Alipašino",
        "longitude": 18.34853628435741,
        "latitude": 43.8438732545777
      },
      {
        "id": "bingo_009",
        "name": "Maximarket Ciglane",
        "longitude": 18.40974025235264,
        "latitude": 43.865503821041585
      },
      {
        "id": "bingo_010",
        "name": "Supermarket Grbavica",
        "longitude": 18.39165336077372,
        "latitude": 43.84974216020453
      },
      {
        "id": "bingo_011",
        "name": "Minimarket Centar Kranjčevićeva",
        "longitude": 18.403938501800233,
        "latitude": 43.85836524644128
      },
      {
        "id": "bingo_012",
        "name": "Minimarket Buća Potok",
        "longitude": 18.36594303643125,
        "latitude": 43.85533612139113
      },
      {
        "id": "bingo_013",
        "name": "Minimarket Hrasno",
        "longitude": 18.3851653947357,
        "latitude": 43.85037811043592
      },
      {
        "id": "bingo_014",
        "name": "Minimarket Boljakov Potok",
        "longitude": 18.345244398120496,
        "latitude": 43.852936824240395
      },
      {
        "id": "bingo_015",
        "name": "Minimarket Stup 2",
        "longitude": 18.33290787663464,
        "latitude": 43.84248465758971
      },
      {
        "id": "bingo_016",
        "name": "Hipermarket Kolodvorska",
        "longitude": 18.38932942487582,
        "latitude": 43.856790977772455
      },
      {
        "id": "bingo_017",
        "name": "Supermarket Tuzlanska Sarajevo",
        "longitude": 18.364961435339865,
        "latitude": 43.855516816610745
      },
      {
        "id": "bingo_018",
        "name": "Hipermarket Bare",
        "longitude": 18.402985412233406,
        "latitude": 43.87850772706548
      },
      {
        "id": "bingo_019",
        "name": "Hipermarket Vogošća",
        "longitude": 18.360309525746597,
        "latitude": 43.89689770627765
      },
      {
        "id": "bingo_020",
        "name": "Hipermarket BCC Sarajevo",
        "longitude": 18.35392277078567,
        "latitude": 43.850227963387475
      },
      {
        "id": "bingo_021",
        "name": "Minimarket Novi Grad",
        "longitude": 18.3440733554607,
        "latitude": 43.829659360894226
      },
      {
        "id": "bingo_022",
        "name": "Supermarket Stup",
        "longitude": 18.32595891853544,
        "latitude": 43.83966440026338
      },
      {
        "id": "bingo_023",
        "name": "Minimarket Dobrinja 3",
        "longitude": 18.34767835674532,
        "latitude": 43.831468931785814
      },
      {
        "id": "bingo_024",
        "name": "Minimarket Hrasnica",
        "longitude": 18.31793324040874,
        "latitude": 43.79590795552872
      },
      {
        "id": "bingo_025",
        "name": "Minimarket Kolonija",
        "longitude": 18.312280564518826,
        "latitude": 43.815232706274855
      },
      {
        "id": "bingo_026",
        "name": "Minimarket Čekaluša",
        "longitude": 18.416987480153374,
        "latitude": 43.862234249529166
      },
      {
        "id": "bingo_027",
        "name": "Minimarket Teheranski Trg",
        "longitude": 18.341633134309415,
        "latitude": 43.839948923944256
      },
      {
        "id": "bingo_028",
        "name": "Minimarket Malta",
        "longitude": 18.37747278421962,
        "latitude": 43.85361310163161
      },
      {
        "id": "bingo_029",
        "name": "Hipermarket Lukavica, Istočno Sarajevo",
        "longitude": 18.361751954435572,
        "latitude": 43.82384835892689
      },
      {
        "id": "bingo_030",
        "name": "Hipermarket Merkur Otoka",
        "longitude": 18.36704068977096,
        "latitude": 43.85087088763688
      },
      {
        "id": "bingo_031",
        "name": "Supermarket Alta",
        "longitude": 18.405580951556896,
        "latitude": 43.8564014366777
      },
      {
        "id": "bingo_032",
        "name": "Supermarket Ilidža",
        "longitude": 18.30765674191189,
        "latitude": 43.83196057203259
      },
      {
        "id": "bingo_033",
        "name": "Minimarket Vogošća",
        "longitude": 18.345915866623685,
        "latitude": 43.90007367968428
      },
      {
        "id": "bingo_034",
        "name": "Hipermarket Breza",
        "longitude": 18.25601607140251,
        "latitude": 44.0020646396253
      },
      {
        "id": "bingo_035",
        "name": "Supermarket Visoko",
        "longitude": 18.162282148567257,
        "latitude": 44.00021020416387
      },
      {
        "id": "bingo_036",
        "name": "Hipermarket Kakanj",
        "longitude": 18.117941896920858,
        "latitude": 44.12896108356487
      },
      {
        "id": "bingo_037",
        "name": "TC Visoko",
        "longitude": 18.169076354054354,
        "latitude": 43.998553276912645
      },
      {
        "id": "bingo_038",
        "name": "Hipermarket Kiseljak",
        "longitude": 18.08148992509677,
        "latitude": 43.940579584535556
      },
      {
        "id": "bingo_039",
        "name": "Maximarket Crkvice",
        "longitude": 17.919854362944015,
        "latitude": 44.1999048555238
      },
      {
        "id": "bingo_040",
        "name": "Supermarket Zenica, Travnička",
        "longitude": 17.898132487525302,
        "latitude": 44.199080075572674
      },
      {
        "id": "bingo_041",
        "name": "TC Zenica",
        "longitude": 17.937758954593424,
        "latitude": 44.19220008725966
      },
      {
        "id": "bingo_042",
        "name": "Minimarket Zenica",
        "longitude": 17.92977550091658,
        "latitude": 44.19508380871511
      },
      {
        "id": "bingo_043",
        "name": "TC Džananović",
        "longitude": 17.912917314936493,
        "latitude": 44.202670492265824
      },
      {
        "id": "bingo_044",
        "name": "Minimarket 2 Zenica",
        "longitude": 17.8973566453734,
        "latitude": 44.20659313659163
      },
      {
        "id": "bingo_045",
        "name": "Supermarket Busovača",
        "longitude": 17.880566479736533,
        "latitude": 44.10047140790177
      },
      {
        "id": "bingo_046",
        "name": "TC Travnik",
        "longitude": 17.64805881469582,
        "latitude": 44.22566995912364
      },
      {
        "id": "bingo_047",
        "name": "Supermarket Turbe",
        "longitude": 17.578017707437414,
        "latitude": 44.242247627212585
      },
      {
        "id": "bingo_048",
        "name": "Hipermarket Bugojno",
        "longitude": 17.43607926401189,
        "latitude": 44.05499593621473
      },
      {
        "id": "bingo_049",
        "name": "Hipermarket Prijedor 2",
        "longitude": 16.705019765703803,
        "latitude": 44.97403000607199
      },
      {
        "id": "bingo_050",
        "name": "Hipermarket Donji Vakuf",
        "longitude": 17.392891323912572,
        "latitude": 44.14068366216457
      },
      {
        "id": "bingo_051",
        "name": "Hipermarket Jajce",
        "longitude": 17.26315794337257,
        "latitude": 44.34321668254478
      },
      {
        "id": "bingo_052",
        "name": "Hipermarket Goražde",
        "longitude": 18.975376594718384,
        "latitude": 43.65964783309143
      },
      {
        "id": "bingo_053",
        "name": "Supermarket Goražde",
        "longitude": 18.976103084410195,
        "latitude": 43.66467100968426
      },
      {
        "id": "bingo_054",
        "name": "Supermarket Olovo",
        "longitude": 18.619275603064658,
        "latitude": 44.12819297840633
      },
      {
        "id": "bingo_055",
        "name": "Supermarket Olovo",
        "longitude": 18.580198754590942,
        "latitude": 44.12880078293915
      },
      {
        "id": "bingo_056",
        "name": "Hipermarket Doboj-Jug",
        "longitude": 18.05712783672971,
        "latitude": 44.69965531844894
      },
      {
        "id": "bingo_057",
        "name": "Hipermarket Tešanj",
        "longitude": 17.999708579172108,
        "latitude": 44.62445390727729
      },
      {
        "id": "bingo_058",
        "name": "Hipermarket Zavidovići",
        "longitude": 18.15372669693442,
        "latitude": 44.44478652269317
      },
      {
        "id": "bingo_059",
        "name": "Hipermarket Maglaj",
        "longitude": 18.091507381514827,
        "latitude": 44.548066304062004
      },
      {
        "id": "bingo_060",
        "name": "Minimarket 1 Maglaj",
        "longitude": 18.09503259605643,
        "latitude": 44.54628807445534
      },
      {
        "id": "bingo_061",
        "name": "Minimarket 2 Maglaj",
        "longitude": 18.10062526164708,
        "latitude": 44.54736337276514
      },
      {
        "id": "bingo_062",
        "name": "Minimarket Vozuća",
        "longitude": 18.35865656809658,
        "latitude": 44.37987609263603
      },
      {
        "id": "bingo_063",
        "name": "Supermarket Stupine B-12",
        "longitude": 18.692846910433428,
        "latitude": 44.5310947331458
      },
      {
        "id": "bingo_064",
        "name": "Hipermarket Konjic",
        "longitude": 17.96223130993103,
        "latitude": 43.65531897098041
      },
      {
        "id": "bingo_065",
        "name": "TC Mostar",
        "longitude": 17.82347287050111,
        "latitude": 43.365170933519934
      },
      {
        "id": "bingo_066",
        "name": "Minimarket Mostar",
        "longitude": 17.804316798277178,
        "latitude": 43.35047088816613
      },
      {
        "id": "bingo_067",
        "name": "Hipermarket 2 Mostar",
        "longitude": 17.83144693921775,
        "latitude": 43.305790067550774
      },
      {
        "id": "bingo_068",
        "name": "Hipermarket Centar Mostar",
        "longitude": 17.804582155527097,
        "latitude": 43.35293046253167
      },
      {
        "id": "bingo_069",
        "name": "Minimarket 1 Mostar",
        "longitude": 17.802562858924144,
        "latitude": 43.348507183182825
      },
      {
        "id": "bingo_070",
        "name": "Minimarket 2 Mostar",
        "longitude": 17.794842235068547,
        "latitude": 43.3504679354073
      },
      {
        "id": "bingo_071",
        "name": "Supermarket Mostar",
        "longitude": 17.812801350375576,
        "latitude": 43.34290400928171
      },
      {
        "id": "bingo_072",
        "name": "Supermarket 2 Mostar",
        "longitude": 17.81335420854125,
        "latitude": 43.355420773191376
      },
      {
        "id": "bingo_073",
        "name": "Supermarket Jablanica",
        "longitude": 17.761799428248754,
        "latitude": 43.66085450071618
      },
      {
        "id": "bingo_074",
        "name": "Supermarket Neum",
        "longitude": 17.622298188824203,
        "latitude": 42.92520886917378
      },
      {
        "id": "bingo_075",
        "name": "Hipermarket Trebinje",
        "longitude": 18.350566935581128,
        "latitude": 42.70512750506408
      },
      {
        "id": "bingo_076",
        "name": "Hipermarket 2 Trebinje",
        "longitude": 18.339321795263547,
        "latitude": 42.706295472509176
      },
      {
        "id": "bingo_077",
        "name": "Supermarket 1 Bihać",
        "longitude": 15.864144318499234,
        "latitude": 44.815935737154255
      },
      {
        "id": "bingo_078",
        "name": "Hipermarket 2 Cazin",
        "longitude": 15.92024025530154,
        "latitude": 44.96578099690169
      },
      {
        "id": "bingo_079",
        "name": "Hipermarket Velika Kladuša",
        "longitude": 15.811625095793088,
        "latitude": 45.17852827836328
      },
      {
        "id": "bingo_080",
        "name": "Supermarket Sanski Most",
        "longitude": 16.67235376876645,
        "latitude": 44.76284099275793
      },
      {
        "id": "bingo_081",
        "name": "Tržni centar Prijedor",
        "longitude": 16.730146178728123,
        "latitude": 44.97728066902475
      },
      {
        "id": "bingo_082",
        "name": "Hipermarket Banja Luka",
        "longitude": 17.209795352775455,
        "latitude": 44.80910955785754
      },
      {
        "id": "bingo_083",
        "name": "TC Hipermarket Bijeljina",
        "longitude": 19.2050431725383,
        "latitude": 44.76119176469688
      },
      {
        "id": "bingo_084",
        "name": "TC Brčko",
        "longitude": 18.80881252025435,
        "latitude": 44.86406129545326
      },
      {
        "id": "bingo_085",
        "name": "Supermarket Kozluk",
        "longitude": 19.113670823800955,
        "latitude": 44.50011177691159
      },
      {
        "id": "bingo_086",
        "name": "Hipermarket Luke",
        "longitude": 18.70775922779627,
        "latitude": 44.53152818871383
      },
      {
        "id": "bingo_087",
        "name": "Minimarket Šićki",
        "longitude": 18.593878576299293,
        "latitude": 44.52235331010782
      },
      {
        "id": "bingo_088",
        "name": "Hipermarket Ušće Tuzla",
        "longitude": 18.706803502385522,
        "latitude": 44.53065338410683
      },
      {
        "id": "bingo_089",
        "name": "Hipermarket Bulevar",
        "longitude": 18.691607559393894,
        "latitude": 44.53409733138224
      },
      {
        "id": "bingo_090",
        "name": "Hipermarket Irac Tuzla",
        "longitude": 18.656610915602368,
        "latitude": 44.53715168323061
      },
      {
        "id": "bingo_091",
        "name": "Minimarket Dragodol",
        "longitude": 18.662714369172125,
        "latitude": 44.54445586274872
      },
      {
        "id": "bingo_092",
        "name": "Hipermarket Bingo City Centar",
        "longitude": 18.651798031284727,
        "latitude": 44.53231889507531
      },
      {
        "id": "bingo_093",
        "name": "Hipermarket Pecara",
        "longitude": 18.698292913535735,
        "latitude": 44.53646100402259
      },
      {
        "id": "bingo_094",
        "name": "Hipermarket Kalesija",
        "longitude": 18.881377393689924,
        "latitude": 44.43773726506686
      },
      {
        "id": "bingo_095",
        "name": "Hipermarket Lukavac",
        "longitude": 18.5265385503335,
        "latitude": 44.52926573892949
      },
      {
        "id": "bingo_096",
        "name": "TC SREBRENIK- market",
        "longitude": 18.498373468958704,
        "latitude": 44.70138626977877
      },
      {
        "id": "bingo_097",
        "name": "Hipermarket Živinice",
        "longitude": 18.642086917495664,
        "latitude": 44.45649894106883
      },
      {
        "id": "bingo_098",
        "name": "Hipermarket Kladanj",
        "longitude": 18.695758625760256,
        "latitude": 44.22701944011438
      },
      {
        "id": "bingo_099",
        "name": "Supermarket Lukavac",
        "longitude": 18.537259347797953,
        "latitude": 44.53025456313465
      },
      {
        "id": "bingo_100",
        "name": "Hipermarket Ciljuge",
        "longitude": 18.678956981595007,
        "latitude": 44.437606418618635
      }
    ],
    "vehicles": {
      "van": {
        "count": 14,
        "capacity_kg": 1300,
        "fixed_cost_bam": 40,
        "cost_per_km_bam": 1.2
      },
      "truck": {
        "count": 22,
        "capacity_kg": 6500,
        "fixed_cost_bam": 70,
        "cost_per_km_bam": 1.7
      }
    }
  }
};
const mainPanel = document.getElementById("top");
function previewInstance() {
    const custom = instance.value === "custom";
    const info = bingoPreview[instance.value];
    result = null;
    mapRequest++;
    geometryRequest?.abort();
    comparison.hidden = true;
    mainPanel.classList.add("before-plan");
    mainPanel.classList.toggle("benchmark-preview", !custom && !info);
    singleButton.disabled = allButton.disabled = routeChoice.disabled = true;
    progressText.textContent = "";
    document.getElementById("fleet-count")?.remove();
    fleetList.replaceChildren();
    stats.replaceChildren();
    const points = custom ? customPoints : info?.points;
    const vehicles = custom ? {truck:fleet("truck"),van:fleet("van")} : info?.vehicles;
    const pending = "Nakon izračuna";
    addStat("Lokacije za dostavu", points ? Math.max(0,points.length-1) : pending, "markets");
    addStat("Raspoloživa vozila", vehicles ? vehicles.truck.count + vehicles.van.count : pending, "vehicles");
    addStat(info || custom ? "Ukupna kilometraža" : "Ukupna udaljenost", pending, "distance");
    addStat(info || custom ? "Ukupni trošak" : "Rezultat", pending, "cost");
    for (const value of stats.querySelectorAll("strong")) {
        if (value.textContent === pending) value.classList.add("pending-value");
    }
    if (!vehicles) return;
    for (const type of ["truck","van"]) {
        const v = vehicles[type];
        const card = document.createElement("div");
        card.className = "available-vehicle";
        const image = document.createElement("span");
        image.className = "vehicle-photo " + type;
        const title = document.createElement("strong");
        title.textContent = type === "truck" ? "Kamioni" : "Kombiji";
        const details = document.createElement("dl");
        const fixed = Number.isInteger(v.fixed_cost_bam) ? number(v.fixed_cost_bam) : formatMetric(v.fixed_cost_bam);
        for (const [label, value] of [
            ["Raspoloživo vozila", v.count],
            ["Kapacitet po vozilu", number(v.capacity_kg) + " kg"],
            ["Fiksni trošak", fixed + " KM"],
            ["Trošak po kilometru", formatMetric(v.cost_per_km_bam) + " KM"]
        ]) {
            const key = document.createElement("dt");
            const amount = document.createElement("dd");
            key.textContent = label;
            amount.textContent = value;
            details.append(key, amount);
        }
        card.append(image, title, details);
        fleetList.append(card);
    }
    const total = Object.values(vehicles).reduce((sum, v) => sum + v.count * v.capacity_kg, 0);
    const summary = document.createElement("div");
    summary.className = "fleet-total";
    const kg = document.createElement("b");
    kg.textContent = number(total) + " kg";
    summary.append("Ukupni kapacitet flote", kg);
    fleetList.append(summary);
    if (!prepareMap(false)) return;
    map.invalidateSize({animate:false});
    bounds = L.latLngBounds([]);
    points.forEach((point,i)=>{
        const pos = [point.latitude,point.longitude];
        bounds.extend(pos);
        const label = document.createElement("span");
        label.textContent = point.name || (i ? "Market " + i : "Depo");
        L.marker(pos,{icon:mapPin(i ? "market":"depot"),zIndexOffset:i ? 0 : 2000})
            .bindTooltip(label).addTo(layers);
    });
    if (!points.length) bounds = L.latLngBounds([[42.55,15.72],[45.28,19.65]]);
    centerMap();
}
instance.addEventListener("change", () => {
    showEditor();
    if (instance.value !== "custom" || !editorMap) previewInstance();
});
customEditor.addEventListener("input", event => {
    if (event.target.matches(".fleet input") || result) previewInstance();
});
previewInstance();


form.addEventListener("submit", run);
routeChoice.addEventListener("change", showRoute);
fetch("/api/benchmarks")
    .then(response => response.json())
    .then(benchmarks => {
        for (const benchmark of benchmarks) instance.add(new Option(benchmark.id, benchmark.id));
    })
    .catch(() => { notify("Lista benchmarka nije učitana.", "warning"); });

const navigationLinks = document.querySelectorAll(".sidebar nav a");
for (const link of navigationLinks) {
    link.addEventListener("click", () => {
        for (const other of navigationLinks) other.removeAttribute("aria-current");
        link.setAttribute("aria-current", "location");
    });
}
document.querySelector('a[href="#delivery-schedule"]').addEventListener("click", event => {
    if (!result) {
        event.preventDefault();
        notify("Izračunaj rute za prikaz rasporeda dostave.");
    }
});
