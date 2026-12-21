import { instance, routeChoice, comparison, stats, fleetList, mainPanel } from "./elements.js";
import { state } from "./state.js";
import { addStat } from "./statistics.js";
import { previewFleet } from "./fleet.js";
import { singleButton, allButton, progressText, cancelDrawing, previewMap } from "./map.js";
import { customPoints, fleet } from "./customInstance.js";

let bingoPreview = {};

async function loadPreview() {
    const response = await fetch("/ui/data/bingoPreview.json");
    if (!response.ok) throw new Error("HTTP " + response.status);
    bingoPreview = await response.json();
}

function previewInstance() {
    const custom = instance.value === "custom";
    const info = bingoPreview[instance.value];
    state.result = null;
    cancelDrawing();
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
    previewFleet(vehicles);
    previewMap(points);
}

export { loadPreview, previewInstance };
