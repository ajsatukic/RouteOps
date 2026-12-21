import csv
from math import isclose

from experiments.compare_two_opt_star import cases
from algorithms.initial_routes import DATA_DIR, validate_plan
from experiments.run_benchmark_experiments import objective
from algorithms.simulated_annealing import optimized_anneal
from algorithms.tabu_search import optimized_tabu_search


def main():
    with (DATA_DIR / "elimination_budget_runs.csv").open(encoding="utf-8-sig") as file:
        reference = {(r["instance"], r["algorithm"], int(r["seed"])): r
                     for r in csv.DictReader(file) if int(r["reserve"]) == 250}
    checked = 0
    for name, family, problem, types, start in cases():
        for label, solver in (("anneal", optimized_anneal), ("tabu_search", optimized_tabu_search)):
            for seed in range(1, 11):
                key = name, label, seed
                ref = reference[key]
                _, _, routes = solver(start, types, problem, seed, 5000)
                errors = validate_plan(routes, *problem)
                matches = isclose(objective(routes, family), float(ref["objective"]),
                                  rel_tol=0, abs_tol=1e-6)
                if errors or len(routes) != int(ref["vehicles"]) or not matches:
                    raise ValueError(f"Check failed for {key}: {errors or 'result mismatch'}")
                checked += 1
        print(name, "OK", flush=True)
    if checked != 160:
        raise ValueError(f"Unexpected number of checks: {checked}")
    print("Verified 160 plans.")


if __name__ == "__main__":
    main()
