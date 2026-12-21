import csv
import random
from statistics import mean, stdev
from time import perf_counter

import algorithms.tabu_search as ts
from algorithms.initial_routes import DATA_DIR, schedule_departures, validate_plan

VARIANTS = ("full_solution", "move_based", "no_tabu")
TENURE = 10
SEEDS = range(1, 11)
BATCH_SIZE = 25
BUDGET = 5000


def key(plan):
    """Preserve vehicle slots and stop order, as in the solver's list equality."""
    return tuple(map(tuple, plan))


def arcs(plan):
    """Directed edges per vehicle, including depot (None) at both ends."""
    result = set()
    for slot, route in enumerate(plan):
        if route:
            path = [None, *route, None]
            result.update((slot, a, b) for a, b in zip(path, path[1:]))
    return result


def search(start, types, problem, seed, variant):
    if variant not in VARIANTS:
        raise ValueError(variant)
    rng = random.Random(seed)
    current = start
    best_routes = ts.evaluate(current, types, problem)
    if best_routes is None or validate_plan(best_routes, *problem):
        raise ValueError("Invalid initial plan")
    best_cost = ts.calculate_cost(best_routes)
    tabu = [current] if variant == "full_solution" else []
    if variant == "move_based":
        active = arcs(current)
    visited = {key(current)}
    rejected = revisits = accepted = feasible = 0
    for offset in range(0, BUDGET, BATCH_SIZE):
        choice = None
        lowest = float("inf")
        for _ in range(min(BATCH_SIZE, BUDGET - offset)):
            candidate = ts.make_neighbor(current, rng, types, problem[2])
            routes = ts.evaluate(candidate, types, problem)
            if routes is None:
                continue
            feasible += 1
            cost = ts.calculate_cost(routes)
            forbidden = False
            if variant == "full_solution":
                forbidden = candidate in tabu
            elif variant == "move_based":
                added = arcs(candidate) - active
                forbidden = any(not added.isdisjoint(old) for old in tabu)
            # Aspiration overrides a ban only for a new global best.
            if forbidden and cost >= best_cost:
                rejected += 1
                continue
            if cost < lowest:
                choice = candidate, routes
                lowest = cost
        if choice is None:
            continue
        current, routes = choice
        accepted += 1
        state = key(current)
        revisits += state in visited
        visited.add(state)
        if variant == "full_solution":
            tabu.append(current)
        elif variant == "move_based":
            # Block reintroducing removed arcs for the next TENURE accepted moves.
            updated = arcs(current)
            tabu.append(active - updated)
            active = updated
        if len(tabu) > TENURE:
            tabu.pop(0)
        if lowest < best_cost:
            best_cost, best_routes = lowest, routes

    best_routes = schedule_departures(best_routes, problem)
    metrics = dict(feasible_candidates=feasible, tabu_rejections=rejected,
                   accepted_moves=accepted, revisits=revisits)
    return best_cost, best_routes, metrics


def save(filename, rows):
    with (DATA_DIR / filename).open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved data/{filename}")


def main():
    runs, summary = [], []
    print("Instance Variant        Mean BAM   SD BAM   Rejected  Revisits  Vehicles  Seconds")
    for name in ("small", "large"):
        problem = ts.load_problem(name)
        types, start = ts.load_start(name, problem[0])
        for variant in VARIANTS:
            group = dict(instance=name, variant=variant,
                         tenure=0 if variant == "no_tabu" else TENURE, budget=BUDGET,
                         batch_size=BATCH_SIZE)
            rows = []
            for seed in SEEDS:
                before = perf_counter()
                cost, routes, metrics = search(start, types, problem, seed, variant)
                seconds = perf_counter() - before
                errors = validate_plan(routes, *problem)
                if errors:
                    raise ValueError(f"{group}, seed {seed}: {errors}")
                if variant == "full_solution":
                    _, reference, plan = ts.tabu_search(start, types, problem, seed, BUDGET)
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
            summary.append(row)
            print(f"{name:8} {variant:13} {row['mean_cost_bam']:9.2f} "
                  f"{row['sample_sd_bam']:8.2f} {row['mean_tabu_rejections']:10.1f} "
                  f"{row['mean_revisits']:9.1f} {row['mean_vehicles']:9.1f} "
                  f"{row['mean_seconds']:8.3f}", flush=True)
    save("tabu_memory_runs.csv", runs)
    save("tabu_memory_summary.csv", summary)


if __name__ == "__main__":
    main()
