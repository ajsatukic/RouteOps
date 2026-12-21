import csv
import json
from statistics import mean, stdev
from time import perf_counter

from algorithms.initial_routes import DATA_DIR, validate_plan
from preparation.prepare_benchmarks import BENCHMARKS, load_benchmark, make_start
from experiments.run_benchmark_experiments import objective, rank, start_with_available_vehicles
from algorithms.simulated_annealing import load_problem, load_start, optimized_anneal
from algorithms.tabu_search import optimized_tabu_search

BUDGET = 5000
SEEDS = range(11, 31)
SOLVERS = (("SA", optimized_anneal), ("TS", optimized_tabu_search))


def cases():
    for name in ("small", "large"):
        problem = load_problem(name)
        types, start = load_start(name, problem[0])
        yield name, "bingo", problem, types, start, None, None
    for name, family, count, value in BENCHMARKS:
        problem = load_benchmark(name, family)
        types, start = start_with_available_vehicles(make_start(problem, family), problem[0])
        yield name, family, problem, types, start, count, value


def save(filename, rows):
    with (DATA_DIR / filename).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    runs, summary, plans = [], [], {}
    for name, family, problem, types, start, count, value in cases():
        by_solver = {label: [] for label, _ in SOLVERS}
        plans[name] = {}
        for seed in SEEDS:
            # Alternate execution order to reduce systematic timing bias.
            for label, solver in (SOLVERS if seed % 2 else SOLVERS[::-1]):
                initial = [route[:] for route in start]
                before = perf_counter()
                _, _, routes = solver(initial, types, problem, seed, BUDGET)
                seconds = perf_counter() - before
                errors = validate_plan(routes, *problem)
                if errors:
                    raise ValueError((name, label, seed, errors))
                row = dict(instance=name, family=family, algorithm=label, seed=seed,
                           budget_limit=BUDGET, vehicles=len(routes),
                           objective=round(objective(routes, family), 8),
                           seconds=round(seconds, 6))
                best = plans[name].get(label)
                if best is None or rank(row, family) < rank(best, family):
                    plans[name][label] = dict(row, routes=routes)
                by_solver[label].append(row)
                runs.append(row)
        for label, rows in by_solver.items():
            other = by_solver["TS" if label == "SA" else "SA"]
            pairs = [(rank(a, family), rank(b, family)) for a,b in zip(rows, other)]
            ordered = sorted(rows, key=lambda r: rank(r, family))
            best, worst = ordered[0], ordered[-1]
            costs = [r["objective"] for r in rows]
            # Solomon distance gaps are meaningful only at equal vehicle counts.
            comparable = value is not None and (count is None or count == best["vehicles"])
            summary.append(dict(
                instance=name, family=family, algorithm=label, runs=len(rows),
                wins=sum(a < b for a,b in pairs), ties=sum(a == b for a,b in pairs),
                losses=sum(a > b for a,b in pairs), best_seed=best["seed"],
                best_vehicles=best["vehicles"], best_objective=best["objective"],
                worst_vehicles=worst["vehicles"], worst_objective=worst["objective"],
                mean_vehicles=mean(r["vehicles"] for r in rows),
                mean_objective=round(mean(costs), 6), sd_objective=round(stdev(costs), 6),
                mean_seconds=round(mean(r["seconds"] for r in rows), 6),
                reference_vehicles=count, reference_objective=value,
                vehicle_gap_pct=round(100*(best["vehicles"]/count-1), 4) if count else None,
                objective_gap_pct=round(100*(best["objective"]/value-1), 4) if comparable else None))
        print(name, len(runs), "plans verified so far", flush=True)
    save("final_runs.csv", runs)
    save("final_summary.csv", summary)
    with (DATA_DIR / "final_best_plans.json").open("w", encoding="utf-8") as file:
        json.dump(plans, file, indent=2)


if __name__ == "__main__":
    main()
