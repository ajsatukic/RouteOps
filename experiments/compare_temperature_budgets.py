from statistics import mean, stdev
import experiments.analyze_temperature as test


def main():
    rows, summary = [], []
    previous = test.BUDGET
    try:
        for name in ("small", "large"):
            problem = test.sa.load_problem(name)
            types, start = test.sa.load_start(name, problem[0])
            for budget in (10000, 20000):
                test.BUDGET = budget
                pairs = []
                for seed in test.SEEDS:
                    costs = []
                    for percent in (1, 2):
                        if percent == 2:
                            _, cost, routes = test.sa.anneal(start, types, problem, seed, budget)
                        else:
                            _, _, cost, routes = test.run(start, types, problem, seed, percent)
                        errors = test.validate_plan(routes, *problem)
                        if errors:
                            raise ValueError(errors)
                        costs.append(round(cost, 5))
                    pairs.append(costs)
                    rows.append(dict(instance=name, budget=budget, seed=seed,
                                     cost_1pct_bam=costs[0], cost_2pct_bam=costs[1]))
                a, b = zip(*pairs)
                row = dict(instance=name, budget=budget, pairs=len(pairs),
                           mean_1pct=round(mean(a), 5), mean_2pct=round(mean(b), 5),
                           sd_1pct=round(stdev(a), 5), sd_2pct=round(stdev(b), 5),
                           wins_1pct=sum(x < y for x, y in pairs),
                           ties=sum(x == y for x, y in pairs))
                summary.append(row)
                print(row, flush=True)
    finally:
        test.BUDGET = previous
    test.save("temperature_budget_pairs.csv", rows)
    test.save("temperature_budget_summary.csv", summary)


if __name__ == "__main__":
    main()
