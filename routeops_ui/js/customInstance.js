import { instance } from "./elements.js";
import { setStatus } from "./notifications.js";
import { mapPin } from "./map.js";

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
    customEditor.dispatchEvent(new Event("pointschange"));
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

export { customEditor, customPoints, editorMap, showEditor, fleet, customPayload };
