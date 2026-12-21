import random

from benchmarks.read_benchmarks import read_hd, read_solomon
from algorithms.initial_routes import build_plan, check_route, validate_plan


BENCHMARKS = [
    ("c101.txt", "solomon", 10, 828.94),
    ("c201.txt", "solomon", 3, 591.56),
    ("r101.txt", "solomon", 19, 1650.80),
    ("rc201.txt", "solomon", 4, 1406.94),
    ("C101.100A.txt", "hd", None, 8828.94),
    ("C201.100A.txt", "hd", None, 6082.38),
]


def load_benchmark(filename, family):
    if family == "solomon":
        customers, fleet, distances, times = read_solomon(filename)
    else:
        customers, fleet, distances, times = read_hd(filename)

    # For Solomon, make using one more vehicle cost more than any
    # possible difference in total distance.
    vehicle_penalty = (2 * len(customers) + 1) * max(map(max, distances))

    vehicle_types = {}
    for index, (capacity, count, fixed_cost) in enumerate(fleet):
        if count > 0:
            vehicle_types[f"type_{index + 1}"] = {
                "count": count,
                "capacity_kg": capacity,
                "fixed_cost_bam": vehicle_penalty if family == "solomon" else fixed_cost,
                "cost_per_km_bam": 1,
            }

    _, opening, closing, _ = customers[0]
    markets = {}
    indexes = {}

    for index in range(1, len(customers)):
        demand, start, end, service = customers[index]
        market_id = str(index)
        allowed = []
        for vehicle_type, vehicle in vehicle_types.items():
            if demand <= vehicle["capacity_kg"]:
                allowed.append(vehicle_type)
        markets[market_id] = {
            "id": market_id,
            "name": f"Customer {index}",
            "demand_kg": demand,
            "window_minutes": [start, end],
            "service_minutes": service,
            "allowed_types": allowed,
        }
        indexes[market_id] = index

    instance = {
        "depot": {"window_minutes": [opening, closing]},
        "vehicle_types": vehicle_types,
        "markets": list(markets.values()),
    }
    # Convert to the numeric scale expected by the existing route checker.
    # Benchmark objective values are expressed in benchmark units.
    roads = {
        "distances_m": [[value * 1000 for value in row] for row in distances],
        "durations_s": [[value * 60 for value in row] for row in times],
    }
    return instance, roads, markets, indexes


def try_clustered_start(problem):
    instance, roads, markets, indexes = problem
    available = {}
    for name, vehicle in instance["vehicle_types"].items():
        available[name] = vehicle["count"]

    groups = [[market_id] for market_id in markets]

    def group_distance(first, second):
        return max(
            roads["distances_m"][indexes[a]][indexes[b]]
            for a in groups[first] for b in groups[second]
        )

    while len(groups) > sum(available.values()):
        pairs = [(a, b) for a in range(len(groups)) for b in range(a)]
        first, second = min(pairs, key=lambda pair: group_distance(*pair))
        groups[second] += groups.pop(first)

    groups.sort(
        key=lambda group: -sum(markets[key]["demand_kg"] for key in group)
    )
    routes = []
    for group in groups:
        group.sort(key=lambda key: markets[key]["window_minutes"][1])
        best = None
        for vehicle_type in available:
            if available[vehicle_type] == 0:
                continue
            route, _ = check_route(group, vehicle_type, instance, roads, markets, indexes)
            if route is not None and (best is None or route["cost_bam"] < best["cost_bam"]):
                best = route
        if best is None:
            return None
        available[best["vehicle_type"]] -= 1
        routes.append(best)

    return routes


def try_hd_start(problem):
    instance, roads, markets, indexes = problem
    vehicle_types = []
    for name, vehicle in instance["vehicle_types"].items():
        vehicle_types.extend([name] * vehicle["count"])

    rng = random.Random(42)
    market_ids = list(markets)

    for attempt in range(500):
        rng.shuffle(market_ids)
        if attempt % 3 == 0:
            # Visit customers with close deadlines first, with small seeded variations.
            market_ids.sort(
                key=lambda key: markets[key]["window_minutes"][1] + rng.uniform(-200, 200)
            )
        stops = [[] for _ in vehicle_types]
        route_costs = [0] * len(stops)

        for market_id in market_ids:
            best_route = None
            best_index = None
            best_increase = float("inf")

            for index, route_stops in enumerate(stops):
                for position in range(len(route_stops) + 1):
                    proposed = route_stops[:position] + [market_id] + route_stops[position:]
                    route, _ = check_route(
                        proposed, vehicle_types[index], instance, roads, markets, indexes
                    )
                    if route is None:
                        continue
                    # Use distance for construction to keep nearby customers together.
                    increase = route["distance_km"] - route_costs[index]
                    if increase < best_increase:
                        best_route = route
                        best_index = index
                        best_increase = increase

            if best_route is None:
                break
            stops[best_index] = best_route["stops"]
            route_costs[best_index] = best_route["distance_km"]
        else:
            routes = []
            for index, route_stops in enumerate(stops):
                if route_stops:
                    route, _ = check_route(
                        route_stops, vehicle_types[index], instance, roads, markets, indexes
                    )
                    routes.append(route)
            return routes

    raise ValueError("No feasible placement found after 500 construction attempts")


def make_start(problem, family):
    instance, roads, markets, indexes = problem
    try:
        routes = build_plan(instance, roads, markets, indexes)
    except ValueError:
        if family != "hd":
            raise
        routes = try_clustered_start(problem)
        if routes is None:
            routes = try_hd_start(problem)

    for index, route in enumerate(routes, start=1):
        route["vehicle_id"] = f"vehicle_{index:03d}"
    errors = validate_plan(routes, instance, roads, markets, indexes)
    if errors:
        raise ValueError("\n".join(errors))

    return routes


def main():
    for filename, family, _, _ in BENCHMARKS:
        problem = load_benchmark(filename, family)
        try:
            routes = make_start(problem, family)
        except ValueError as error:
            print(f"{filename}: initial plan failed: {error}")
            continue
        if family == "solomon":
            value = sum(route["distance_km"] for route in routes)
            label = "distance"
        else:
            value = sum(route["cost_bam"] for route in routes)
            label = "cost"
        print(f"{filename}: {len(routes)} vehicles, {label} {value:.2f}")


if __name__ == "__main__":
    main()
