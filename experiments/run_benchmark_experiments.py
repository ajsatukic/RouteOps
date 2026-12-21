import json
from statistics import mean
from time import perf_counter

from algorithms.initial_routes import DATA_DIR
from preparation.prepare_benchmarks import BENCHMARKS, load_benchmark, make_start
from experiments.run_experiments import BUDGET, SEEDS, save_csv
from algorithms.simulated_annealing import anneal
from algorithms.tabu_search import tabu_search


def start_with_available_vehicles(routes, instance):
    vehicle_types = [route["vehicle_type"] for route in routes]
    stops = [route["stops"][:] for route in routes]

    for vehicle_type, vehicle in instance["vehicle_types"].items():
        unused = vehicle["count"] - vehicle_types.count(vehicle_type)
        for _ in range(unused):
            vehicle_types.append(vehicle_type)
            stops.append([])

    return vehicle_types, stops


def objective(routes, family):
    if family == "solomon":
        return sum(route["distance_km"] for route in routes)
    return sum(route["cost_bam"] for route in routes)


def rank(run, family):
    if family == "solomon":
        return run["vehicles"], run["objective"]
    return (run["objective"],)


def gap(result, reference):
    return 100 * (result - reference) / reference


def main():
    all_runs = []
    summary = []
    best_plans = {}
    algorithms = [("simulated_annealing", anneal), ("tabu_search", tabu_search)]

    for filename, family, reference_vehicles, reference_value in BENCHMARKS:
        problem = load_benchmark(filename, family)
        initial_routes = make_start(problem, family)
        vehicle_types, start = start_with_available_vehicles(initial_routes, problem[0])

        for name, algorithm in algorithms:
            runs = []
            best = None
            best_routes = None
            for seed in SEEDS:
                started = perf_counter()
                _, _, routes = algorithm(start, vehicle_types, problem, seed, BUDGET)
                elapsed = perf_counter() - started
                run = {
                    "instance": filename,
                    "family": family,
                    "algorithm": name,
                    "seed": seed,
                    "evaluations": BUDGET,
                    "vehicles": len(routes),
                    "objective": objective(routes, family),
                    "elapsed_seconds": elapsed,
                }
                runs.append(run)
                if best is None or rank(run, family) < rank(best, family):
                    best = run
                    best_routes = routes

            worst = max(runs, key=lambda run: rank(run, family))
            vehicle_gap = ""
            objective_gap = ""
            if family == "solomon":
                vehicle_gap = round(gap(best["vehicles"], reference_vehicles), 2)
                if best["vehicles"] == reference_vehicles:
                    objective_gap = round(gap(best["objective"], reference_value), 2)
            else:
                objective_gap = round(gap(best["objective"], reference_value), 2)

            summary.append({
                "instance": filename,
                "family": family,
                "algorithm": name,
                "runs": len(runs),
                "evaluations_per_run": BUDGET,
                "best_seed": best["seed"],
                "best_vehicles": best["vehicles"],
                "best_objective": round(best["objective"], 2),
                "mean_vehicles": round(mean(run["vehicles"] for run in runs), 2),
                "mean_objective": round(mean(run["objective"] for run in runs), 2),
                "worst_vehicles": worst["vehicles"],
                "worst_objective": round(worst["objective"], 2),
                "reference_vehicles": reference_vehicles,
                "reference_objective": reference_value,
                "vehicle_gap_percent": vehicle_gap,
                "objective_gap_percent": objective_gap,
                "mean_elapsed_seconds": round(mean(run["elapsed_seconds"] for run in runs), 4),
            })

            for run in runs:
                all_runs.append({
                    **run,
                    "objective": round(run["objective"], 2),
                    "elapsed_seconds": round(run["elapsed_seconds"], 4),
                })
            # The shared evaluator uses Bingo field names internally.
            clean_routes = []
            for route in best_routes:
                clean_routes.append({
                    "vehicle_id": route["vehicle_id"],
                    "vehicle_type": route["vehicle_type"],
                    "stops": route["stops"],
                    "load": route["load_kg"],
                    "distance": route["distance_km"],
                    "start_time": route["start_minutes"],
                    "return_time": route["return_minutes"],
                })
            best_plans.setdefault(filename, {})[name] = {
                "seed": best["seed"],
                "vehicle_count": best["vehicles"],
                "objective": best["objective"],
                "routes": clean_routes,
            }
            print(f"{filename} | {name}: {best['vehicles']} vehicles, "
                  f"objective {best['objective']:.2f}", flush=True)

    save_csv("benchmark_experiment_runs.csv", all_runs)
    save_csv("benchmark_experiment_summary.csv", summary)
    with (DATA_DIR / "benchmark_best_plans.json").open("w", encoding="utf-8") as file:
        json.dump(best_plans, file, indent=2)
        file.write("\n")

    print(f"Saved {len(all_runs)} runs and {len(summary)} summary rows in data/.")


if __name__ == "__main__":
    main()
