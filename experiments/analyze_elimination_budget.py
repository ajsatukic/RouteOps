import argparse
from concurrent.futures import ProcessPoolExecutor
from statistics import mean, stdev

import experiments.compare_route_elimination as exp
from experiments.compare_guided_moves import save

RESERVES = (0, 100, 250, 500, 750, 1000)


def experiment(task):
    case, algorithm = task
    name, family, problem, types, start = case
    module, solver = ((exp.sa, exp.sa.anneal) if algorithm == "anneal"
                      else (exp.ts, exp.ts.tabu_search))
    nearby = exp.nearest(problem)
    runs, summaries = [], []
    prior = exp.RESERVE
    try:
        for reserve in RESERVES:
            exp.RESERVE = reserve
            group = dict(instance=name, family=family, algorithm=algorithm, reserve=reserve)
            rows = []
            for seed in range(1, 11):
                row = exp.run(module, solver, problem, start, types, family, nearby,
                              seed, reserve > 0)
                rows.append(dict(group, **row))
            runs.extend(rows)
            if reserve == 0:
                baseline = rows
            pairs = [(exp.rank(a, family), exp.rank(b, family)) for a,b in zip(rows, baseline)]
            best = min(rows, key=lambda r: exp.rank(r, family))
            summary = dict(group, wins=sum(a < b for a,b in pairs),
                           ties=sum(a == b for a,b in pairs), losses=sum(a > b for a,b in pairs),
                           removed=sum(r["removed"] for r in rows),
                           best_vehicles=best["vehicles"], best_objective=best["objective"],
                           sd_objective=round(stdev(r["objective"] for r in rows), 6))
            for field in ("vehicles", "objective", "repair_checks", "seconds"):
                summary["mean_" + field] = round(mean(r[field] for r in rows), 6)
            summaries.append(summary)
    finally:
        exp.RESERVE = prior
    return runs, summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1, choices=range(1, 17))
    args = parser.parse_args()
    tasks = [(case, algorithm) for case in exp.cases() for algorithm in ("anneal", "tabu_search")]
    runs, summaries = [], []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for rows, summary in pool.map(experiment, tasks):
            runs.extend(rows)
            summaries.extend(summary)
            print(rows[0]["instance"], rows[0]["algorithm"], "done", len(runs), flush=True)
    save("elimination_budget_runs.csv", runs)
    save("elimination_budget_summary.csv", summaries)
    print("Reserve  Wins  Ties  Losses  Removed  (vs zero reserve)")
    for reserve in RESERVES:
        group = [r for r in summaries if r["reserve"] == reserve]
        print(reserve, *[sum(r[k] for r in group) for k in ("wins", "ties", "losses", "removed")])


if __name__ == "__main__":
    main()
