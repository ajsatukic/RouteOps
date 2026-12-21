def format_time(minutes):
    hours = minutes // 60
    remaining_minutes = minutes % 60
    return f"{hours:02d}:{remaining_minutes:02d}"


depot = "Depot"
depot_opening = 8 * 60
depot_closing = 11 * 60

markets = {
    "A": {
        "load": 300,
        "window_start": 8 * 60 + 40,
        "window_end": 9 * 60 + 15,
        "unloading_time": 15,
        "allowed_types": ["van", "truck"],
    },
    "B": {
        "load": 450,
        "window_start": 9 * 60,
        "window_end": 9 * 60 + 30,
        "unloading_time": 10,
        "allowed_types": ["van", "truck"],
    },
    "C": {
        "load": 350,
        "window_start": 9 * 60 + 15,
        "window_end": 10 * 60,
        "unloading_time": 20,
        "allowed_types": ["van"],
    },
}

vehicle_types = {
    "van": {"capacity": 1100, "fixed_cost": 40, "cost_per_km": 1.20},
    "truck": {"capacity": 3000, "fixed_cost": 70, "cost_per_km": 1.70},
}

vehicles = {
    "Van 1": "van",
    "Truck 1": "truck",
}

available_vehicles = {
    "van": 1,
    "truck": 1,
}

# Each leg contains the distance in kilometers and the travel time in minutes.
road_data = {
    (depot, "A"): (18, 25),
    ("A", "B"): (12, 20),
    ("B", "C"): (9, 15),
    ("C", depot): (21, 30),
}

routes = [
    {
        "vehicle": "Van 1",
        "start_time": 8 * 60,
        "stops": ["A", "B", "C"],
    },
]

violations = []
market_visits = {}
vehicle_use = {}
vehicles_used_by_type = {}
total_cost = 0
complete_road_data = True

for market_name in markets:
    market_visits[market_name] = 0

for vehicle_id in vehicles:
    vehicle_use[vehicle_id] = 0

for vehicle_type in vehicle_types:
    vehicles_used_by_type[vehicle_type] = 0

for route in routes:
    vehicle_id = route["vehicle"]
    vehicle_type = vehicles[vehicle_id]
    vehicle = vehicle_types[vehicle_type]
    departure = route["start_time"]
    stops = route["stops"]

    print(f"\nRoute for {vehicle_id}")

    if vehicle_use[vehicle_id] == 0:
        vehicles_used_by_type[vehicle_type] += 1

    vehicle_use[vehicle_id] += 1

    if departure < depot_opening or departure > depot_closing:
        violations.append(f"{vehicle_id}: departure is outside depot hours.")

    route_load = 0

    for market_name in stops:
        market_visits[market_name] += 1
        market = markets[market_name]
        route_load += market["load"]

        if vehicle_type not in market["allowed_types"]:
            violations.append(
                f"{vehicle_id}: access to market {market_name} is not allowed."
            )

    print(f"Load: {route_load} / {vehicle['capacity']} kg")

    if route_load > vehicle["capacity"]:
        extra_load = route_load - vehicle["capacity"]
        violations.append(f"{vehicle_id}: capacity exceeded by {extra_load} kg.")

    route_distance = 0
    previous_stop = depot
    route_has_road_data = True

    # Add the depot as the final stop so that the return trip is included.
    for next_stop in stops + [depot]:
        leg = (previous_stop, next_stop)

        if leg not in road_data:
            violations.append(
                f"{vehicle_id}: missing road data for {previous_stop} -> {next_stop}."
            )
            route_has_road_data = False
            complete_road_data = False
            break

        distance, travel_time = road_data[leg]
        route_distance += distance
        arrival = departure + travel_time

        if next_stop == depot:
            print(f"Return to depot: {format_time(arrival)}")

            if arrival < depot_opening or arrival > depot_closing:
                violations.append(f"{vehicle_id}: return is outside depot hours.")
        else:
            market = markets[next_stop]
            unloading_start = max(arrival, market["window_start"])
            waiting = unloading_start - arrival
            departure = unloading_start + market["unloading_time"]

            if unloading_start > market["window_end"]:
                violations.append(
                    f"{vehicle_id}: unloading at market {next_stop} starts too late."
                )

            print(f"\nMarket {next_stop}")
            print(f"Arrival: {format_time(arrival)}")
            print(f"Waiting: {waiting} minutes")
            print(f"Unloading starts: {format_time(unloading_start)}")
            print(f"Departure: {format_time(departure)}")

        previous_stop = next_stop

    if route_has_road_data:
        driving_cost = route_distance * vehicle["cost_per_km"]
        route_cost = vehicle["fixed_cost"] + driving_cost
        total_cost += route_cost

        print(f"\nRoute distance: {route_distance} km")
        print(f"Route cost: {route_cost:.2f} BAM")

for market_name in market_visits:
    visits = market_visits[market_name]

    if visits != 1:
        violations.append(f"Market {market_name}: expected 1 visit, found {visits}.")

for vehicle_id in vehicle_use:
    if vehicle_use[vehicle_id] > 1:
        violations.append(f"{vehicle_id}: assigned to more than one route.")

for vehicle_type in vehicles_used_by_type:
    if vehicles_used_by_type[vehicle_type] > available_vehicles[vehicle_type]:
        violations.append(f"Too many vehicles of type '{vehicle_type}' are used.")

if not complete_road_data:
    print("\nTotal plan cost is unavailable because road data is missing.")

if violations:
    print("\nThe plan failed validation:")

    for violation in violations:
        print(f"- {violation}")
else:
    print(f"\nTotal plan cost: {total_cost:.2f} BAM")
    print("The plan passes validation.")