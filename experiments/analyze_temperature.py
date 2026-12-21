import csv
import math
import random
from statistics import mean, stdev
from time import perf_counter

import algorithms.simulated_annealing as sa
from algorithms.initial_routes import DATA_DIR, schedule_departures, validate_plan

PERCENTAGES = (0.25, 0.5, 1, 2, 5, 10)
SEEDS = range(1, 11)
BUDGET = 5000


def run(start, types, problem, seed, percent):
    # Mirror the production acceptance rule and relative cooling schedule.
    rng = random.Random(seed)
    current = [route[:] for route in start]
    routes = sa.evaluate(current, types, problem)
    if routes is None:
        raise ValueError("Infeasible initial plan")
    initial = cost = best = sa.calculate_cost(routes)
    best_routes = routes
    temperature = t0 = max(1.0, initial * percent / 100)
    cooling = 0.001 ** (1 / BUDGET)
    for _ in range(BUDGET):
        candidate = sa.make_neighbor(current, rng, types, problem[2])
        routes = sa.evaluate(candidate, types, problem)
        if routes is not None:
            value = sa.calculate_cost(routes)
            delta = value - cost
            if delta <= 0 or rng.random() < math.exp(-delta / temperature):
                current, cost = candidate, value
                if value < best:
                    best, best_routes = value, routes
        temperature *= cooling
    return initial, t0, best, schedule_departures(best_routes, problem)


def save(filename, rows):
    with (DATA_DIR / filename).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved data/{filename}")


def main():
    runs, summary = [], []
    print("Instance  Percent   Mean BAM   SD BAM   Vehicles   Seconds")
    for name in ("small", "large"):
        problem = sa.load_problem(name)
        types, start = sa.load_start(name, problem[0])
        for percent in PERCENTAGES:
            group = dict(instance=name, budget=BUDGET, initial_percent=percent)
            rows = []
            for seed in SEEDS:
                before = perf_counter()
                initial, t0, cost, routes = run(start, types, problem, seed, percent)
                elapsed = perf_counter() - before
                errors = validate_plan(routes, *problem)
                if errors or not math.isclose(cost, sa.calculate_cost(routes)):
                    raise ValueError(f"Invalid result: {group}, seed {seed}, {errors}")
                if percent == 2:
                    # Exclude baseline verification from the measured runtime.
                    _, reference, plan = sa.anneal(start, types, problem, seed, BUDGET)
                    if reference != cost or plan != routes:
                        raise ValueError(f"Baseline mismatch: {name}, seed {seed}")
                rows.append(dict(group, seed=seed, initial_cost_bam=initial,
                                 initial_temperature=t0, cost_bam=round(cost, 5),
                                 vehicles=len(routes), seconds=round(elapsed, 6)))
            runs.extend(rows)
            costs = [r["cost_bam"] for r in rows]
            avg, sd = mean(costs), stdev(costs)
            vehicles = mean(r["vehicles"] for r in rows)
            seconds = mean(r["seconds"] for r in rows)
            summary.append(dict(group, runs=len(rows), min_cost_bam=min(costs),
                                max_cost_bam=max(costs), mean_cost_bam=round(avg, 5),
                                sample_stdev_bam=round(sd, 5), mean_vehicles=vehicles,
                                mean_seconds=round(seconds, 6)))
            print(f"{name:8} {percent:7.2f}% {avg:10.2f} {sd:8.2f} "
                  f"{vehicles:10.1f} {seconds:9.3f}", flush=True)
    save("temperature_runs.csv", runs)
    save("temperature_summary.csv", summary)


if __name__ == "__main__":
    main()
