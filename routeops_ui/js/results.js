import { routeChoice, stats, fleetList, mainPanel } from "./elements.js";
import { state } from "./state.js";
import { number, vehicleLabel } from "./utils.js";
import { addStat } from "./statistics.js";
import { showFleet } from "./fleet.js";
import { drawMap, resetMode } from "./map.js";
import { showSchedule } from "./schedule.js";

function showRoute() {
    const selected = Number(routeChoice.value);
    const route = state.result.routes[selected];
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
    showSchedule(route, Boolean(state.result.family));
    drawMap();
}

function showResult(data) {
    mainPanel.classList.remove("before-plan","benchmark-preview");
    resetMode();
    for (const route of data.routes) {
        for (const stop of route.schedule) stop.name = stop.name?.replace(/ *[\u2013\u2014] */g, ", ");
    }
    state.result = data;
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

export { showRoute, showResult };
