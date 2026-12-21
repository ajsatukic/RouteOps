import random
from statistics import mean
from time import perf_counter
from unittest.mock import patch

import algorithms.simulated_annealing as sa
import algorithms.tabu_search as ts
from experiments.compare_guided_moves import guided, nearest, save
from experiments.compare_two_opt_star import cases
from algorithms.initial_routes import check_route, schedule_departures, validate_plan
from experiments.run_benchmark_experiments import objective, rank

BUDGET = 5000
RESERVE = 500


def score(routes, family):
    value = objective(routes, family)
    return (len(routes), value) if family == "solomon" else (value,)


def eliminate(routes, problem, family, seed):
    rng = random.Random(seed + 10000)
    used = successes = attempts = 0
    while used < RESERVE and len(routes) > 1:
        sources = list(range(len(routes)))
        rng.shuffle(sources)
        sources.sort(key=lambda k: len(routes[k]["stops"]))
        progress = used
        for source in sources:
            if used >= RESERVE:
                break
            attempts += 1
            trial = routes.copy()
            stops = trial.pop(source)["stops"][:]
            rng.shuffle(stops)
            for stop in stops:
                # Try every insertion position in random order until feasible.
                positions = [(k, j) for k, row in enumerate(trial)
                             for j in range(len(row["stops"]) + 1)]
                rng.shuffle(positions)
                inserted = False
                for k, j in positions:
                    if used >= RESERVE:
                        break
                    row = trial[k]
                    path = row["stops"][:]
                    path.insert(j, stop)
                    used += 1
                    new, _ = check_route(path, row["vehicle_type"], *problem)
                    if new is not None:
                        new["vehicle_id"] = row["vehicle_id"]
                        trial[k] = new
                        inserted = True
                        break
                if not inserted:
                    break
            else:
                if used == RESERVE:
                    break
                used += 1  # Score the completed plan, including rejected repairs.
                if score(trial, family) < score(routes, family):
                    routes = trial
                    successes += 1
                    break
        if used == progress:
            break
    return schedule_departures(routes, problem), used, attempts, successes


def run(module, solver, problem, start, types, family, nearby, seed, repair):
    limit = BUDGET - RESERVE if repair else BUDGET
    original = module.make_neighbor
    calls = 0

    def generate(plan, rng, vehicle_types, markets):
        nonlocal calls
        calls += 1
        return guided(plan, rng, vehicle_types, markets, nearby, original)

    before = perf_counter()
    with patch.object(module, "make_neighbor", generate):
        _, _, routes = solver([r[:] for r in start], types, problem, seed, limit)
    initial_count = len(routes)
    initial_value = objective(routes, family)
    used = attempts = removed = 0
    if repair:
        routes, used, attempts, removed = eliminate(routes, problem, family, seed)
    elapsed = perf_counter() - before
    errors = validate_plan(routes, *problem)
    if errors or calls != limit or calls + used > BUDGET or initial_count - removed != len(routes):
        raise ValueError((seed, errors, calls, used))
    return dict(seed=seed, variant="elimination" if repair else "guided",
                vehicles=len(routes), objective=round(objective(routes, family), 8),
                before_vehicles=initial_count, before_objective=round(initial_value, 8),
                search_calls=calls, repair_checks=used, attempts=attempts,
                removed=removed, seconds=round(elapsed, 6))


def main():
    runs, summaries = [], []
    for name, family, problem, types, start in cases():
        nearby = nearest(problem)
        for module, solver in ((sa, sa.anneal), (ts, ts.tabu_search)):
            group = dict(instance=name, family=family, algorithm=solver.__name__)
            pairs = []
            for seed in range(1, 11):
                pair = [run(module, solver, problem, start, types, family, nearby, seed, repair)
                        for repair in (False, True)]
                pairs.append(pair)
                runs.extend(dict(group, **r) for r in pair)
            scores = [(rank(a, family), rank(b, family)) for a, b in pairs]
            row = dict(group, wins=sum(b < a for a,b in scores),
                       ties=sum(b == a for a,b in scores), losses=sum(b > a for a,b in scores),
                       removed=sum(b["removed"] for a,b in pairs))
            for rows in zip(*pairs):
                prefix = rows[0]["variant"] + "_"
                best = min(rows, key=lambda r: rank(r, family))
                row[prefix + "best_vehicles"] = best["vehicles"]
                row[prefix + "best_objective"] = best["objective"]
                for field in ("vehicles", "objective", "seconds"):
                    row[prefix + "mean_" + field] = round(mean(r[field] for r in rows), 6)
            summaries.append(row)
            print(name, solver.__name__, "wins/ties/losses:", row["wins"], row["ties"],
                  row["losses"], "removed:", row["removed"], flush=True)
    save("route_elimination_runs.csv", runs)
    save("route_elimination_summary.csv", summaries)


if __name__ == "__main__":
    main()
