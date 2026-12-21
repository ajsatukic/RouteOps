import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def read_data(filename):
    with (DATA_DIR / filename).open(encoding="utf-8") as file:
        return json.load(file)


def check_route(stops, vehicle_type, instance, roads, markets, indexes, start_minutes=None):
    vehicle = instance["vehicle_types"][vehicle_type]
    opening, closing = instance["depot"]["window_minutes"]
    start = opening if start_minutes is None else start_minutes
    if not opening <= start <= closing:
        return None, "departure outside depot hours"
    departure = start
    previous = 0
    load = 0
    distance_m = 0

    for market_id in stops:
        market = markets[market_id]
        index = indexes[market_id]

        if vehicle_type not in market["allowed_types"]:
            return None, f"{market_id}: vehicle type is not allowed"

        load += market["demand_kg"]
        if load > vehicle["capacity_kg"]:
            return None, f"{market_id}: vehicle capacity exceeded"

        distance_m += roads["distances_m"][previous][index]
        arrival = departure + roads["durations_s"][previous][index] / 60
        window_start, window_end = market["window_minutes"]
        service_start = max(arrival, window_start)

        if service_start > window_end:
            return None, f"{market_id}: unloading starts after the window closes"

        departure = service_start + market["service_minutes"]
        previous = index

    distance_m += roads["distances_m"][previous][0]
    return_time = departure + roads["durations_s"][previous][0] / 60
    if return_time > closing:
        return None, "vehicle returns after the depot closes"

    distance_km = distance_m / 1000
    cost = vehicle["fixed_cost_bam"] + distance_km * vehicle["cost_per_km_bam"]

    return {
        "vehicle_type": vehicle_type,
        "stops": stops,
        "start_minutes": start,
        "return_minutes": return_time,
        "load_kg": load,
        "distance_km": distance_km,
        "cost_bam": cost,
    }, None


def market_order(market, roads, indexes):
    # Prioritize markets with fewer vehicle options and earlier closing times.
    drive_seconds = roads["durations_s"][0][indexes[market["id"]]]
    return (len(market["allowed_types"]), market["window_minutes"][1], -drive_seconds)


def build_plan(instance, roads, markets, indexes):
    routes = []
    available = {}
    for vehicle_type, vehicle in instance["vehicle_types"].items():
        available[vehicle_type] = vehicle["count"]

    ordered_markets = sorted(
        markets.values(), key=lambda market: market_order(market, roads, indexes)
    )

    for market in ordered_markets:
        market_id = market["id"]
        best_route = None
        best_route_index = None
        best_increase = float("inf")

        for route_index, route in enumerate(routes):
            stops = route["stops"]

            for position in range(len(stops) + 1):
                candidate_stops = stops[:position] + [market_id] + stops[position:]
                candidate, _ = check_route(
                    candidate_stops, route["vehicle_type"], instance, roads, markets, indexes
                )
                if candidate is not None:
                    increase = candidate["cost_bam"] - route["cost_bam"]
                    if increase < best_increase:
                        best_route = candidate
                        best_route_index = route_index
                        best_increase = increase

        for vehicle_type in market["allowed_types"]:
            if available[vehicle_type] == 0:
                continue

            candidate, _ = check_route(
                [market_id], vehicle_type, instance, roads, markets, indexes
            )
            if candidate is not None and candidate["cost_bam"] < best_increase:
                best_route = candidate
                best_route_index = None
                best_increase = candidate["cost_bam"]

        if best_route is None:
            raise ValueError(f"No feasible placement found for {market_id} ({market['name']})")

        if best_route_index is None:
            available[best_route["vehicle_type"]] -= 1
            routes.append(best_route)
        else:
            routes[best_route_index] = best_route

    return routes


def schedule_departures(routes, problem):
    """Latest whole-minute starts with unchanged return times on static road matrices."""
    instance, roads, markets, indexes = problem
    # Solomon and HD matrices have no geographical locations.
    if not roads.get("locations"):
        return routes

    scheduled = []
    for route in routes:
        best = route
        low = int(route["start_minutes"]) + 1
        high = int(route["return_minutes"])
        # Leaving later cannot make an arrival earlier in this model.
        while low <= high:
            mid = (low + high) // 2
            candidate, _ = check_route(route["stops"], route["vehicle_type"], *problem,
                                       start_minutes=mid)
            if candidate and candidate["return_minutes"] <= route["return_minutes"] + 1e-7:
                best = candidate
                low = mid + 1
            else:
                high = mid - 1
        scheduled.append({**route, **best})
    return scheduled


def validate_plan(routes, instance, roads, markets, indexes):
    visits = {}
    vehicle_counts = {}
    used_vehicles = set()
    errors = []

    for route in routes:
        vehicle_id = route["vehicle_id"]
        if vehicle_id in used_vehicles:
            errors.append(f"{vehicle_id}: assigned to more than one route")
        used_vehicles.add(vehicle_id)

        if not roads.get("locations") and route["start_minutes"] != instance["depot"]["window_minutes"][0]:
            errors.append(f"{vehicle_id}: unexpected benchmark departure")

        vehicle_type = route["vehicle_type"]
        vehicle_counts[vehicle_type] = vehicle_counts.get(vehicle_type, 0) + 1
        checked, error = check_route(route["stops"], vehicle_type, instance, roads, markets, indexes,
                                     start_minutes=route["start_minutes"])
        if checked and abs(checked["return_minutes"] - route["return_minutes"]) > 1e-7:
            errors.append(f"{vehicle_id}: inconsistent return time")
        if error:
            errors.append(f"{route['vehicle_id']}: {error}")

        for market_id in route["stops"]:
            visits[market_id] = visits.get(market_id, 0) + 1

    for market_id in markets:
        if visits.get(market_id, 0) != 1:
            errors.append(f"{market_id}: expected exactly one visit")

    for vehicle_type, count in vehicle_counts.items():
        if count > instance["vehicle_types"][vehicle_type]["count"]:
            errors.append(f"{vehicle_type}: too many vehicles used")

    return errors


def run_instance(name):
    instance = read_data(f"bingo_instance_{name}.json")
    roads = read_data(instance["road_matrix_file"])
    indexes = {location["id"]: index for index, location in enumerate(roads["locations"])}
    markets = {market["id"]: market for market in instance["markets"]}
    routes = build_plan(instance, roads, markets, indexes)

    # Each route gets a separate vehicle.
    for number, route in enumerate(routes, start=1):
        route["vehicle_id"] = f"vehicle_{number:03d}"

    errors = validate_plan(routes, instance, roads, markets, indexes)
    if errors:
        raise ValueError("\n".join(errors))

    cost = sum(route["cost_bam"] for route in routes)
    data = {"instance": instance["name"], "total_cost_bam": cost, "routes": routes}
    filename = f"initial_routes_{name}.json"

    with (DATA_DIR / filename).open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")

    print(f"{name}: {len(markets)} markets, {len(routes)} routes, {cost:.2f} BAM")
    print(f"Saved data/{filename}")


def main():
    for name in ("small", "large"):
        try:
            run_instance(name)
        except ValueError as error:
            raise SystemExit(f"Initial plan failed for {name}: {error}")


if __name__ == "__main__":
    main()
