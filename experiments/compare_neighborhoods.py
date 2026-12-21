import csv
from statistics import mean
from time import perf_counter
import algorithms.simulated_annealing as sa
import algorithms.tabu_search as ts
from algorithms.initial_routes import DATA_DIR, validate_plan

def run(module, solver, problem, types, start, seed, variant):
    original = module.make_neighbor
    original_eval = module.evaluate
    calls = changed_ok = unchanged = 0
    changed = False

    def generate(plan, rng, vehicle_types, markets):
        nonlocal calls, changed, unchanged
        if variant == "original":
            candidate = sa.original_neighbor(plan, rng)
        elif variant == "filter_2opt":
            candidate = original(plan, rng, vehicle_types, markets, reverse=True)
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
    assert calls == 5000 and not validate_plan(routes, *problem)
    return round(cost, 5), len(routes), calls, changed_ok, unchanged, round(elapsed, 5)

def main():
    with open(DATA_DIR / "neighborhood_comparison.csv","w",newline="",encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["instance","algorithm","variant","seed","cost_bam","vehicles","evaluations","changed_feasible","unchanged","seconds"])
        for name in ("small","large"):
            problem = sa.load_problem(name)
            types,start = sa.load_start(name,problem[0])
            for module,solver in [(sa,sa.anneal),(ts,ts.tabu_search)]:
                for variant in ("original","filter","filter_2opt"):
                    rows = []
                    for seed in range(1,11):
                        row = run(module,solver,problem,types,start,seed,variant)
                        writer.writerow([name,solver.__name__,variant,seed,*row])
                        rows.append(row)
                    print(name,solver.__name__,variant,*[round(mean(col),3) for col in zip(*rows)],flush=True)

if __name__ == "__main__":
    main()
