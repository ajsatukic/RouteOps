import csv
from statistics import mean, stdev
from time import perf_counter

from algorithms.initial_routes import DATA_DIR, validate_plan
from algorithms.simulated_annealing import anneal, load_problem, load_start
from algorithms.tabu_search import tabu_search

BUDGETS = (1000, 2500, 5000, 10000, 20000)
SEEDS = range(1, 11)
SOLVERS = (anneal, tabu_search)


def save_csv(filename, rows):
    path = DATA_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {path}")


def run_group(name, solver, budget, problem, types, start):
    group = {"instance": name, "algorithm": solver.__name__, "budget": budget}
    runs = []
    for seed in SEEDS:
        plan = [route[:] for route in start]
        before = perf_counter()
        _, cost, routes = solver(plan, types, problem, seed, budget)
        seconds = perf_counter() - before
        errors = validate_plan(routes, *problem)
        if errors:
            raise ValueError(f"{group}, seed {seed}: {errors}")
        runs.append(dict(group, seed=seed, cost_bam=round(cost, 5),
                         vehicles=len(routes), seconds=round(seconds, 6)))

    costs = [run["cost_bam"] for run in runs]
    summary = dict(
        group, runs=len(runs), min_cost_bam=min(costs), max_cost_bam=max(costs),
        mean_cost_bam=round(mean(costs), 5),
        sample_stdev_bam=round(stdev(costs), 5),
        mean_seconds=round(mean(run["seconds"] for run in runs), 6),
        mean_vehicles=mean(run["vehicles"] for run in runs),
    )
    return runs, summary


def main():
    runs, summaries = [], []
    print("Instance Algorithm     Budget  Mean (BAM)   SD (BAM)  Seconds  Vehicles")
    for name in ("small", "large"):
        problem = load_problem(name)
        types, start = load_start(name, problem[0])
        for solver in SOLVERS:
            for budget in BUDGETS:
                group, row = run_group(name, solver, budget, problem, types, start)
                runs.extend(group)
                summaries.append(row)
                print(f"{name:8} {solver.__name__:12} {budget:7} "
                      f"{row['mean_cost_bam']:11.2f} {row['sample_stdev_bam']:10.2f} "
                      f"{row['mean_seconds']:8.3f} {row['mean_vehicles']:9.1f}", flush=True)
    save_csv("budget_runs.csv", runs)
    save_csv("budget_summary.csv", summaries)


if __name__ == "__main__":
    main()
