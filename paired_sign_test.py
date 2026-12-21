import csv
from math import comb
from pathlib import Path
import sys

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/final_runs.csv")
pairs = {}
with path.open(encoding="utf-8-sig") as stream:
    for row in csv.DictReader(stream):
        key = row["instance"], int(row["seed"])
        group = pairs.setdefault(key, {})
        method = row["algorithm"]
        if method in group or int(row["budget_limit"]) != 5000:
            raise ValueError(row)
        value = float(row["objective"])
        group[method] = (int(row["vehicles"]), value) if row["family"] == "solomon" else (value,)
assert len(pairs) == 160 and all(set(g) == {"SA", "TS"} for g in pairs.values())
for instance in dict.fromkeys(k[0] for k in pairs):
    sample = [pairs[instance, seed] for seed in range(11, 31)]
    wins = sum(g["SA"] < g["TS"] for g in sample)
    losses = sum(g["SA"] > g["TS"] for g in sample)
    n = wins + losses
    p = min(1, 2 * sum(comb(n, i) for i in range(min(wins, losses)+1)) / 2**n)
    print(instance, wins, 20-n, losses, f"{p:.9f}", p < 0.05/8)
