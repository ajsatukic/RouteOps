from statistics import mean
from time import perf_counter
from unittest.mock import patch

import algorithms.simulated_annealing as sa
import algorithms.tabu_search as ts
from experiments.compare_guided_moves import guided, nearest, save
from algorithms.initial_routes import validate_plan
from preparation.prepare_benchmarks import BENCHMARKS, load_benchmark, make_start
from experiments.run_benchmark_experiments import objective, rank, start_with_available_vehicles

BUDGET = 5000


def run(module, solver, problem, start, types, family, nearby, seed, variant):
    original = module.make_neighbor
    evaluate = module.evaluate
    count = feasible = 0
    changed = False

    def generate(plan, rng, vehicle_types, markets):
        nonlocal count, changed
        if variant == "guided":
            candidate = guided(plan, rng, vehicle_types, markets, nearby, original)
        else:
            candidate = original(plan, rng, vehicle_types, markets)
        count += 1
        changed = candidate != plan
        return candidate

    def measure(*args):
        nonlocal feasible
        result = evaluate(*args)
        if changed and result is not None:
            feasible += 1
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
                evaluations=count, changed_feasible=feasible, seconds=round(elapsed, 6))


def main():
    runs, summaries = [], []
    for name, family, *_ in BENCHMARKS:
        problem = load_benchmark(name, family)
        initial = make_start(problem, family)
        types, start = start_with_available_vehicles(initial, problem[0])
        nearby = nearest(problem)
        for module, solver in ((sa, sa.anneal), (ts, ts.tabu_search)):
            group = dict(instance=name, family=family, algorithm=solver.__name__)
            pairs = []
            for seed in range(1, 11):
                pair = [run(module, solver, problem, start, types, family, nearby, seed, v)
                        for v in ("baseline", "guided")]
                pairs.append(pair)
                runs.extend(dict(group, **r) for r in pair)
            scores = [(rank(a, family), rank(b, family)) for a, b in pairs]
            summary = dict(group, guided_wins=sum(b < a for a, b in scores),
                           ties=sum(b == a for a, b in scores),
                           baseline_wins=sum(b > a for a, b in scores))
            for rows in zip(*pairs):
                prefix = rows[0]["variant"] + "_"
                best = min(rows, key=lambda r: rank(r, family))
                summary[prefix + "best_vehicles"] = best["vehicles"]
                summary[prefix + "best_objective"] = best["objective"]
                for field in ("vehicles", "objective", "changed_feasible", "seconds"):
                    summary[prefix + "mean_" + field] = round(mean(r[field] for r in rows), 6)
            summaries.append(summary)
            print(name, solver.__name__, "guided wins/ties/baseline wins:",
                  summary["guided_wins"], summary["ties"], summary["baseline_wins"], flush=True)
    save("guided_benchmark_runs.csv", runs)
    save("guided_benchmark_summary.csv", summaries)


if __name__ == "__main__":
    main()
