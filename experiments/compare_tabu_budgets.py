from statistics import mean, stdev
from time import perf_counter
import experiments.compare_tabu_memory as exp


def main():
    runs, summaries = [], []
    old = exp.BUDGET, exp.TENURE, exp.BATCH_SIZE
    exp.BATCH_SIZE = 25
    try:
        for name in ("small", "large"):
            problem = exp.ts.load_problem(name)
            types, start = exp.ts.load_start(name, problem[0])
            for budget in (10000, 20000):
                exp.BUDGET = budget
                full, move = [], []
                for seed in range(1, 11):
                    for variant, tenure, costs in (("full_solution", 10, full),
                                                  ("move_based", 5, move)):
                        exp.TENURE = tenure
                        before = perf_counter()
                        cost, routes, metrics = exp.search(start, types, problem, seed, variant)
                        seconds = perf_counter() - before
                        errors = exp.validate_plan(routes, *problem)
                        if errors:
                            raise ValueError(f"{name} {budget} {seed} {variant}: {errors}")
                        costs.append(round(cost, 5))
                        runs.append(dict(instance=name, budget=budget, seed=seed,
                                         variant=variant, tenure=tenure, batch_size=25,
                                         cost_bam=costs[-1], vehicles=len(routes),
                                         seconds=round(seconds, 6), **metrics))
                delta = [a - b for a, b in zip(full, move)]
                row = dict(instance=name, budget=budget, pairs=len(delta),
                           full_mean_bam=round(mean(full), 5), move_mean_bam=round(mean(move), 5),
                           full_sd_bam=round(stdev(full), 5), move_sd_bam=round(stdev(move), 5),
                           move_savings_bam=round(mean(delta), 5),
                           full_wins=sum(x < 0 for x in delta), ties=delta.count(0),
                           move_wins=sum(x > 0 for x in delta))
                summaries.append(row)
                print(row, flush=True)
    finally:
        exp.BUDGET, exp.TENURE, exp.BATCH_SIZE = old
    exp.save("tabu_budget_runs.csv", runs)
    exp.save("tabu_budget_summary.csv", summaries)


if __name__ == "__main__":
    main()
