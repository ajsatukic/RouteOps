import csv
from statistics import mean
from time import perf_counter

from algorithms.initial_routes import DATA_DIR
from algorithms.simulated_annealing import anneal, load_problem, load_start
from algorithms.tabu_search import tabu_search


SEEDS = range(1, 11)
BUDGET = 5000


def save_csv(filename, rows):
    with (DATA_DIR / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    all_runs = []
    summary = []
    algorithms = [
        ("simulated_annealing", anneal),
        ("tabu_search", tabu_search),
    ]

    for name in ("small", "large"):
        problem = load_problem(name)
        vehicle_types, start = load_start(name, problem[0])

        for algorithm_name, algorithm in algorithms:
            costs = []
            times = []

            for seed in SEEDS:
                started = perf_counter()
                initial_cost, best_cost, routes = algorithm(
                    start, vehicle_types, problem, seed, BUDGET
                )
                elapsed = perf_counter() - started
                costs.append(best_cost)
                times.append(elapsed)
                all_runs.append({
                    "instance": name,
                    "algorithm": algorithm_name,
                    "seed": seed,
                    "candidate_evaluations": BUDGET,
                    "initial_cost_bam": round(initial_cost, 2),
                    "best_cost_bam": round(best_cost, 2),
                    "vehicles_used": len(routes),
                    "elapsed_seconds": round(elapsed, 4),
                })

            summary.append({
                "instance": name,
                "algorithm": algorithm_name,
                "runs": len(costs),
                "candidate_evaluations_per_run": BUDGET,
                "best_cost_bam": round(min(costs), 2),
                "mean_cost_bam": round(mean(costs), 2),
                "worst_cost_bam": round(max(costs), 2),
                "mean_elapsed_seconds": round(mean(times), 4),
            })
            print(f"{name} | {algorithm_name}: best {min(costs):.2f}, "
                  f"mean {mean(costs):.2f}, worst {max(costs):.2f} BAM")

    save_csv("bingo_experiment_runs.csv", all_runs)
    save_csv("bingo_experiment_summary.csv", summary)
    print("Saved both experiment CSV files in data/.")


if __name__ == "__main__":
    main()
