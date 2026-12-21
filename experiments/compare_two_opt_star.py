from statistics import mean, stdev
from time import perf_counter
from unittest.mock import patch

import algorithms.simulated_annealing as sa
import algorithms.tabu_search as ts
from experiments.compare_guided_moves import guided, nearest, save
from algorithms.initial_routes import validate_plan
from preparation.prepare_benchmarks import BENCHMARKS, load_benchmark, make_start
from experiments.run_benchmark_experiments import objective, rank, start_with_available_vehicles

BUDGET = 5000


VARIANTS = ("baseline", "guided", "guided_2opt_star")


def exchange(plan, rng, types, markets):
    """Exchange tails without reversing them. No scoring inside proposal generation."""
    active = [k for k, row in enumerate(plan) if row]
    if len(active) < 2:
        return None
    for _ in range(10):
        a, b = rng.sample(active, 2)
        x, y = plan[a], plan[b]
        i, j = rng.randrange(len(x) + 1), rng.randrange(len(y) + 1)
        if (i == len(x) and j == len(y)) or (i == j == 0):
            continue
        if any(types[b] not in markets[v]["allowed_types"] for v in x[i:]):
            continue
        if any(types[a] not in markets[v]["allowed_types"] for v in y[j:]):
            continue
        result = [row[:] for row in plan]
        result[a], result[b] = x[:i] + y[j:], y[:j] + x[i:]
        return result
    return None


def run(module, solver, problem, start, types, family, nearby, seed, variant):
    original = module.make_neighbor
    evaluate = module.evaluate
    count = feasible = 0
    changed = used_star = False
    star_calls = star_feasible = 0

    def generate(plan, rng, vehicle_types, markets):
        nonlocal count, changed, used_star, star_calls
        candidate = None
        if variant == "guided_2opt_star" and rng.random() < 0.20:
            candidate = exchange(plan, rng, vehicle_types, markets)
        used_star = candidate is not None
        star_calls += used_star
        if variant == "baseline":
            candidate = original(plan, rng, vehicle_types, markets)
        elif candidate is None:
            candidate = guided(plan, rng, vehicle_types, markets, nearby, original)
        count += 1
        changed = candidate != plan
        return candidate

    def measure(*args):
        nonlocal feasible, star_feasible
        result = evaluate(*args)
        if changed and result is not None:
            feasible += 1
            star_feasible += used_star
        return result

    with patch.object(module, "make_neighbor", generate), patch.object(module, "evaluate", measure):
        before = perf_counter()
        _, _, routes = solver([r[:] for r in start], types, problem, seed, BUDGET)
        elapsed = perf_counter() - before
    errors = validate_plan(routes, *problem)
    if errors or count != BUDGET:
        raise ValueError((seed, variant, count, errors))
    return dict(seed=seed, variant=variant, vehicles=len(routes),
                objective=round(objective(routes, family), 8),
                star_calls=star_calls, star_feasible=star_feasible, evaluations=count, changed_feasible=feasible, seconds=round(elapsed, 6))


def cases():
    for name in ("small", "large"):
        problem = sa.load_problem(name)
        types, start = sa.load_start(name, problem[0])
        yield name, "bingo", problem, types, start
    for name, family, *_ in BENCHMARKS:
        problem = load_benchmark(name, family)
        types, start = start_with_available_vehicles(make_start(problem, family), problem[0])
        yield name, family, problem, types, start


def main():
    runs, summary = [], []
    for name, family, problem, types, start in cases():
        nearby = nearest(problem)
        for module, solver in ((sa, sa.anneal), (ts, ts.tabu_search)):
            group = dict(instance=name, family=family, algorithm=solver.__name__)
            by_variant = {v: [] for v in VARIANTS}
            for seed in range(1, 11):
                for variant in VARIANTS:
                    result = run(module, solver, problem, start, types, family, nearby, seed, variant)
                    by_variant[variant].append(result)
                    runs.append(dict(group, **result))
            for variant, rows in by_variant.items():
                comparisons = [(rank(r, family), rank(g, family))
                               for r, g in zip(rows, by_variant["guided"])]
                best = min(rows, key=lambda r: rank(r, family))
                entry = dict(group, variant=variant, best_seed=best["seed"],
                             best_vehicles=best["vehicles"], best_objective=best["objective"],
                             sd_objective=round(stdev(r["objective"] for r in rows), 6),
                             wins_vs_guided=sum(a < b for a, b in comparisons),
                             ties_vs_guided=sum(a == b for a, b in comparisons),
                             losses_vs_guided=sum(a > b for a, b in comparisons))
                for field in ("vehicles", "objective", "changed_feasible", "star_calls",
                              "star_feasible", "seconds"):
                    entry["mean_" + field] = round(mean(r[field] for r in rows), 6)
                summary.append(entry)
            print(name, solver.__name__, "2-opt* vs guided (wins/ties/losses):",
                  entry["wins_vs_guided"], entry["ties_vs_guided"], entry["losses_vs_guided"],
                  flush=True)
    save("two_opt_star_runs.csv", runs)
    save("two_opt_star_summary.csv", summary)


if __name__ == "__main__":
    main()
