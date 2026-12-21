import { routeChoice, fleetList } from "./elements.js";
import { state } from "./state.js";
import { number, iconImage, vehicleLabel, formatMetric } from "./utils.js";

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
        if (state.result.family) {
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
            formatMetric(distance) + (state.result.family ? "" : " km");
        copy.append(title, detail);

        if (!state.result.family && Number.isFinite(route.load_kg)) {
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
            routeChoice.dispatchEvent(new Event("change"));
        };
        fleetList.append(card);
    });
}

function previewFleet(vehicles) {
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
}

export { showFleet, previewFleet };
