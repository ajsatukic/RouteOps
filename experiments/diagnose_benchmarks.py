import csv
from itertools import combinations
from algorithms.initial_routes import DATA_DIR, check_route, validate_plan
from preparation.prepare_benchmarks import BENCHMARKS, load_benchmark, make_start
from experiments.run_benchmark_experiments import start_with_available_vehicles, objective
from algorithms.simulated_annealing import evaluate, calculate_cost


def moves(plan, op):
    stops = [(a, i) for a, route in enumerate(plan) for i in range(len(route))]
    if op == "relocate":
        for a, i in stops:
            source = plan[a][:]
            x = source.pop(i)
            for b, route in enumerate(plan):
                dest = source if a == b else route
                for j in range(len(dest) + 1):
                    if a != b or i != j:
                        yield {a: source, b: dest[:j] + [x] + dest[j:]}
    elif op == "swap":
        for (a, i), (b, j) in combinations(stops, 2):
            change = {a: plan[a][:], b: plan[b][:]}
            change[a][i], change[b][j] = plan[b][j], plan[a][i]
            yield change
    elif op == "two_opt_star":
        for a, b in combinations(range(len(plan)), 2):
            x, y = plan[a], plan[b]
            if not x or not y:
                continue
            for i in range(len(x) + 1):
                for j in range(len(y) + 1):
                    if i < len(x) or j < len(y):
                        yield {a: x[:i] + y[j:], b: y[:j] + x[i:]}


def analyze(filename, family):
    problem = load_benchmark(filename, family)
    initial = make_start(problem, family)
    types, plan = start_with_available_vehicles(initial, problem[0])
    base = evaluate(plan, types, problem)
    if base is None or validate_plan(base, *problem):
        raise ValueError(filename)
    seen = set()
    for op in ("relocate", "swap", "two_opt_star"):
        total = feasible = better = equal = 0
        best = base
        for change in moves(plan, op):
            key = tuple(sorted((k, tuple(v)) for k, v in change.items() if v != plan[k]))
            if not key or key in seen:
                continue
            seen.add(key)
            total += 1
            if any(v and check_route(v, types[k], *problem)[0] is None
                   for k, v in change.items()):
                continue
            candidate = plan[:]
            for k, v in change.items():
                candidate[k] = v
            routes = evaluate(candidate, types, problem)
            if routes is None or validate_plan(routes, *problem):
                raise ValueError("Inconsistent feasibility checks")
            feasible += 1
            delta = calculate_cost(routes) - calculate_cost(base)
            better += delta < -1e-7
            equal += abs(delta) <= 1e-7
            if calculate_cost(routes) < calculate_cost(best) - 1e-7:
                best = routes
        yield dict(instance=filename, operator=op, new_neighbors=total,
                   feasible=feasible, improving=better, equal=equal,
                   worse=feasible-better-equal, start_vehicles=len(base),
                   start_objective=round(objective(base, family), 5),
                   best_vehicles=len(best), best_objective=round(objective(best, family), 5))


def main():
    rows = []
    for name, family, *_ in BENCHMARKS:
        if name in ("r101.txt", "C101.100A.txt"):
            rows.extend(analyze(name, family))
    with (DATA_DIR / "benchmark_diagnostics.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
