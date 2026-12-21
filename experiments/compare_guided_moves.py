import csv
from statistics import mean, stdev
from time import perf_counter
import algorithms.simulated_annealing as sa
import algorithms.tabu_search as ts
from algorithms.initial_routes import DATA_DIR, validate_plan

def nearest(problem):
    _, roads, markets, indices = problem
    distances = roads["distances_m"]
    return {
        x: sorted((y for y in markets if x != y),
                  key=lambda y: distances[indices[x]][indices[y]])[:8]
        for x in markets
    }


def guided(plan, rng, types, markets, nearby, fallback):
    # Keep half the proposals unrestricted. Never score trial insertions here.
    if rng.random() < 0.5:
        return fallback(plan, rng, types, markets)
    positions = {x: (a, i) for a, row in enumerate(plan) for i, x in enumerate(row)}
    x = rng.choice(tuple(positions))
    a, i = positions[x]
    options = []
    for y in nearby[x]:
        b, j = positions[y]
        if types[b] not in markets[x]["allowed_types"]:
            continue
        if a == b and i < j:
            j -= 1
        for k in (j, j + 1):
            if (a, i) != (b, k):
                options.append((b, k))
    if not options:
        return fallback(plan, rng, types, markets)
    b, k = rng.choice(options)
    result = [row[:] for row in plan]
    result[b].insert(k, result[a].pop(i))
    return result


def run(module, solver, problem, types, start, seed, variant, nearby):
    original = module.make_neighbor
    original_eval = module.evaluate
    calls = changed_ok = unchanged = 0
    changed = False

    def generate(plan, rng, vehicle_types, markets):
        nonlocal calls, changed, unchanged
        if variant == "guided":
            candidate = guided(plan, rng, vehicle_types, markets, nearby, original)
        else:
            candidate = original(plan, rng, vehicle_types, markets)
        calls += 1
        changed = plan != candidate
        unchanged += not changed
        return candidate

    def evaluate(*args):
        nonlocal changed_ok
        result = original_eval(*args)
        if changed and result is not None:
            changed_ok += 1
        return result

    module.make_neighbor, module.evaluate = generate, evaluate
    try:
        t = perf_counter()
        _, cost, routes = solver(start, types, problem, seed, 5000)
        elapsed = perf_counter() - t
    finally:
        module.make_neighbor, module.evaluate = original, original_eval
    errors = validate_plan(routes, *problem)
    if calls != 5000 or errors:
        raise ValueError((calls, errors))
    return round(cost, 5), len(routes), calls, changed_ok, unchanged, round(elapsed, 5)


def save(name, rows):
    with (DATA_DIR / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    runs, summary = [], []
    for name in ("small", "large"):
        problem = sa.load_problem(name)
        types, start = sa.load_start(name, problem[0])
        nearby = nearest(problem)
        for module, solver in ((sa, sa.anneal), (ts, ts.tabu_search)):
            for variant in ("baseline", "guided"):
                group = dict(instance=name, algorithm=solver.__name__, variant=variant)
                rows = []
                for seed in range(1, 11):
                    result = run(module, solver, problem, types, start, seed, variant, nearby)
                    cost, vehicles, calls, feasible, unchanged, seconds = result
                    rows.append(dict(group, seed=seed, cost_bam=cost, vehicles=vehicles,
                                     evaluations=calls, changed_feasible=feasible,
                                     unchanged=unchanged, seconds=seconds))
                runs.extend(rows)
                costs = [r["cost_bam"] for r in rows]
                row = dict(group, mean_bam=round(mean(costs), 5), sd_bam=round(stdev(costs), 5),
                           mean_feasible=mean(r["changed_feasible"] for r in rows),
                           mean_seconds=round(mean(r["seconds"] for r in rows), 5))
                print(row, flush=True)
                summary.append(row)
    save("guided_runs.csv", runs)
    save("guided_summary.csv", summary)


if __name__ == "__main__":
    main()
