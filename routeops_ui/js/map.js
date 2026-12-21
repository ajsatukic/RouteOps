import { routeChoice, button } from "./elements.js";
import { state } from "./state.js";
import { formatTime, number, iconImage } from "./utils.js";
import { notify } from "./notifications.js";

const activeRouteColor = "#E45D43";
let map;
let mapRequest = 0;
let geometryRequest;
const roadGeometries = new Map();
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
    const plan = state.result;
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
                routeChoice.dispatchEvent(new Event("change"));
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
    if (!state.result || button.disabled) return;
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

function cancelDrawing() {
    mapRequest++;
    geometryRequest?.abort();
}

function resetMode() {
    map?.invalidateSize({animate:false});
    allRoutes = false;
}

function previewMap(points) {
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

export { mapPin, singleButton, allButton, progressText, drawMap, cancelDrawing, resetMode, previewMap };
