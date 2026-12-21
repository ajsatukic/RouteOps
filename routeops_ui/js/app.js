import { form, instance, routeChoice, button, compareButton, comparison } from "./elements.js";
import { state } from "./state.js";
import { notify } from "./notifications.js";
import { cancelDrawing } from "./map.js";
import { showRoute, showResult } from "./results.js";
import { requestPlan, solveCustom } from "./api.js";
import { showComparison } from "./comparison.js";
import { customEditor, customPoints, editorMap, showEditor } from "./customInstance.js";
import { loadPreview, previewInstance } from "./preview.js";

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
    cancelDrawing();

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
        notify(state.result.feasible ? "Plan dostave je dopustiv." : "Plan ne zadovoljava sva ograničenja.",
            state.result.feasible ? "success" : "error");
    } catch (error) {
        console.error(error);
        const detail = error.message === "Failed to fetch"
            ? "Provjeri vezu sa serverom i pokušaj ponovo." : error.message;
        const incomplete = choice === "custom" && customPoints.length < 2;
        notify((incomplete ? "" : "Plan nije učitan. ") + detail +
            (state.result ? " Ispod je prethodni plan." : ""), incomplete ? "warning" : "error");
    } finally {
        clearTimeout(loadingTimer);
        if (loader.open) loader.close();
        button.disabled = false;
        compareButton.disabled = false;
        routeChoice.disabled = !state.result;
    }
}

customEditor.addEventListener("pointschange", previewInstance);
instance.addEventListener("change", () => {
    showEditor();
    if (instance.value !== "custom" || !editorMap) previewInstance();
});
customEditor.addEventListener("input", event => {
    if (event.target.matches(".fleet input") || state.result) previewInstance();
});
loadPreview().catch(error => {
    console.error(error);
    notify("Pregled podataka nije učitan.", "warning");
}).finally(() => {
    if (!state.result && !button.disabled) previewInstance();
});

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
    if (!state.result) {
        event.preventDefault();
        notify("Izračunaj rute za prikaz rasporeda dostave.");
    }
});
