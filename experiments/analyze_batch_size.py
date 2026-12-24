from statistics import mean, stdev
from time import perf_counter

import experiments.compare_tabu_memory as experiment

SIZES = (5, 10, 20, 25, 50, 100)


def main():
    previous = experiment.BATCH_SIZE, experiment.TENURE, experiment.BUDGET
    runs, summaries = [], []
    print("Instance Batch   Mean BAM   SD BAM   Rejected  Revisits  Vehicles  Seconds")
    try:
        experiment.TENURE, experiment.BUDGET = 10, 5000
        for name in ("small", "large"):
            problem = experiment.ts.load_problem(name)
            types, start = experiment.ts.load_start(name, problem[0])
            for size in SIZES:
                experiment.BATCH_SIZE = size
                group = dict(instance=name, variant="full_solution", tenure=10,
                             budget=experiment.BUDGET, batch_size=experiment.BATCH_SIZE)
                rows = []
                for seed in experiment.SEEDS:
                    before = perf_counter()
                    cost, routes, metrics = experiment.search(
                        start, types, problem, seed, "full_solution"
                    )
                    seconds = perf_counter() - before
                    errors = experiment.validate_plan(routes, *problem)
                    if errors:
                        raise ValueError(f"{group}, seed {seed}: {errors}")
                    if size == 25:
                        _, reference, plan = experiment.ts.tabu_search(start, types, problem, seed, 5000)
                        if reference != cost or plan != routes:
                            raise ValueError(f"Baseline mismatch: {name}, seed {seed}")
                    rows.append(dict(group, seed=seed, cost_bam=round(cost, 5),
                                     vehicles=len(routes), seconds=round(seconds, 6), **metrics))
                runs.extend(rows)
                costs = [r["cost_bam"] for r in rows]
                row = dict(group, runs=len(rows), min_cost_bam=min(costs),
                           max_cost_bam=max(costs), sample_sd_bam=round(stdev(costs), 5))
                for field in ("cost_bam", "vehicles", "seconds", *metrics):
                    row["mean_" + field] = round(mean(r[field] for r in rows), 6)
                summaries.append(row)
                print(f"{name:8} {size:6} {row['mean_cost_bam']:9.2f} "
                      f"{row['sample_sd_bam']:8.2f} {row['mean_tabu_rejections']:10.1f} "
                      f"{row['mean_revisits']:9.1f} {row['mean_vehicles']:9.1f} "
                      f"{row['mean_seconds']:8.3f}", flush=True)
    finally:
        experiment.BATCH_SIZE, experiment.TENURE, experiment.BUDGET = previous
    experiment.save("batch_size_runs.csv", runs)
    experiment.save("batch_size_summary.csv", summaries)


if __name__ == "__main__":
    main()
