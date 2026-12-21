import { customPayload } from "./customInstance.js";

async function requestPlan(choice, algorithm, seed, budget) {
    const benchmark = choice !== "small" && choice !== "large";
    const params = new URLSearchParams({algorithm, seed, budget});
    if (!benchmark) params.set("instance", choice);
    const endpoint = benchmark ? "/api/benchmarks/" + encodeURIComponent(choice) + "/solve" : "/api/solve";
    const response = await fetch(endpoint + "?" + params);
    if (!response.ok) throw new Error("HTTP " + response.status);
    return response.json();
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

export { requestPlan, solveCustom };
