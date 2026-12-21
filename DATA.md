# RouteOps data

## Sources and dates

Store names and addresses come from the Bingo branch directory (`bingo poslovnice.pdf`). Coordinate entry for the Rajlovac depot and 100 stores was completed on 7 December 2026. The small instance uses the first 20 stores. Both instances share the depot.

The six test instances documented on 8 December 2026 come from the [SINTEF Solomon archive](https://www.sintef.no/projectweb/top/vrptw/100-customers/) and the Fachini and Armentano HD archive. They use their own coordinates, units and fleet rules.

## Road distances and travel times

On 7 December 2026, `build_matrices.py` queried the OSRM Table service using the driving profile for each ordered pair of locations. Travel times are static. Both vehicle types use the same matrices.

The depot to TC Hadžići trip (17.16 km, about 21 minutes) was checked manually against Google Maps. Both matrix sizes were verified, with zero diagonals and no missing or negative values.

## Bingo model assumptions

The following parameters are project assumptions. They do not represent verified Bingo operating data.

| Vehicle | Count (small / large) | Capacity | Fixed cost per used vehicle | Cost per km |
| --- | --- | --- | --- | --- |
| Van | 5 / 14 | 1,300 kg | 40 BAM | 1.20 BAM |
| Truck | 6 / 22 | 6,500 kg | 70 BAM | 1.70 BAM |

For store index `i` starting at 1, let `r = i % 3`. Store name prefixes determine the category.

| Prefix | Demand (kg) | Unloading | Access |
| --- | --- | --- | --- |
| Minimarket, Dragstor | 250 + 50r | 10 min | Van |
| Hipermarket, TC, Tržni centar | 1,400 + 200r | 30 min | Truck |
| Other | 650 + 100r | 20 min | Either |

Unloading must start within the receiving window. Trips from the depot of at least two hours use 11:00 to 16:00. Trips under 45 minutes to even-indexed stores use 08:00 to 11:00. All others use 09:00 to 13:00.

Each vehicle can make one round trip between 07:00 and 19:10. Each store receives its full order in one visit. Waiting adds time but no direct cost.

## File formats

- `data/bingo_locations.xlsx` lists IDs, names, addresses and coordinates on the `Lokacije` sheet.
- `data/road_matrix_*.json` stores locations in matrix order, depot first. Entry `[i][j]` gives travel from row i to column j in metres (`distances_m`) or seconds (`durations_s`).
- `data/bingo_instance_*.json` stores the matrix filename, fleet, depot and store constraints. Time windows use minutes after midnight.
- `benchmarks/*.txt` contains the original test instances. Experiment results are stored in CSV files under `data/`.
