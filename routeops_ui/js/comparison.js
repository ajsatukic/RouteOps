import { compareButton, comparison, comparisonSettings } from "./elements.js";
import { formatMetric } from "./utils.js";
import { showResult } from "./results.js";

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

export { showComparison };
