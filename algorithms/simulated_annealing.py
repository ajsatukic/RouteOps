import json
import math
import random
from algorithms.route_optimization import optimize
import sys

from algorithms.initial_routes import schedule_departures, DATA_DIR, check_route, read_data, validate_plan


def load_problem(name):
    instance = read_data(f"bingo_instance_{name}.json")
    roads = read_data(instance["road_matrix_file"])
    markets = {market["id"]: market for market in instance["markets"]}
    indexes = {
        location["id"]: index for index, location in enumerate(roads["locations"])
    }
    return instance, roads, markets, indexes


def load_start(name, instance):
    routes = read_data(f"initial_routes_{name}.json")["routes"]
    vehicle_types = [route["vehicle_type"] for route in routes]
    stops = [route["stops"][:] for route in routes]

    # Empty routes represent vehicles available for future moves.
    for vehicle_type, vehicle in instance["vehicle_types"].items():
        unused = vehicle["count"] - vehicle_types.count(vehicle_type)
        for _ in range(unused):
            vehicle_types.append(vehicle_type)
            stops.append([])

    return vehicle_types, stops


def make_neighbor(plan, rng, vehicle_types=None, markets=None, *, reverse=False):
    """Filter incompatible and unchanged moves. Keep two-argument calls compatible."""
    if vehicle_types is None and markets is None:
        return original_neighbor(plan, rng)
    occupied = [target for target, route in enumerate(plan) if route]
    if not occupied:
        return [row[:] for row in plan]
    # Limit retries when no move is available.
    for _ in range(30):
        source = rng.choice(occupied)
        origin = rng.randrange(len(plan[source]))
        first = plan[source][origin]
        move = rng.random()
        if reverse and move < .2:
            if len(plan[source]) < 3:
                continue
            left, right = sorted(rng.sample(range(len(plan[source])), 2))
            neighbor = [row[:] for row in plan]
            neighbor[source][left:right+1] = reversed(neighbor[source][left:right+1])
        elif move < (.6 if reverse else .5):
            destination = rng.randrange(len(plan))
            if vehicle_types[destination] not in markets[first]["allowed_types"]:
                continue
            target = rng.randrange(len(plan[destination]) + (source != destination))
            if source == destination and origin == target:
                continue
            neighbor = [row[:] for row in plan]
            neighbor[destination].insert(target, neighbor[source].pop(origin))
        else:
            destination = rng.choice(occupied)
            target = rng.randrange(len(plan[destination]))
            second = plan[destination][target]
            if (
                first == second
                or vehicle_types[destination] not in markets[first]["allowed_types"]
                or vehicle_types[source] not in markets[second]["allowed_types"]
            ):
                continue
            neighbor = [row[:] for row in plan]
            neighbor[source][origin], neighbor[destination][target] = second, first
        return neighbor
    return [row[:] for row in plan]


def original_neighbor(stops, rng):
    neighbor = [route[:] for route in stops]
    occupied = [index for index, route in enumerate(neighbor) if route]
    source = rng.choice(occupied)
    origin_position = rng.randrange(len(neighbor[source]))

    if rng.random() < 0.5:
        destination = rng.randrange(len(neighbor))
        market_id = neighbor[source].pop(origin_position)
        new_position = rng.randrange(len(neighbor[destination]) + 1)
        neighbor[destination].insert(new_position, market_id)
    else:
        destination = rng.choice(occupied)
        new_position = rng.randrange(len(neighbor[destination]))
        market_id = neighbor[source][origin_position]
        neighbor[source][origin_position] = neighbor[destination][new_position]
        neighbor[destination][new_position] = market_id

    return neighbor


def evaluate(stops, vehicle_types, problem):
    instance, roads, markets, indexes = problem
    routes = []

    for index, route_stops in enumerate(stops):
        if not route_stops:
            continue

        route, _ = check_route(
            route_stops, vehicle_types[index], instance, roads, markets, indexes
        )
        if route is None:
            return None

        route["vehicle_id"] = f"vehicle_{index + 1:03d}"
        routes.append(route)

    return routes


def calculate_cost(routes):
    return sum(route["cost_bam"] for route in routes)


def optimized_anneal(start, vehicle_types, problem, seed, budget):
    return optimize(anneal, make_neighbor, calculate_cost, start, vehicle_types,
                    problem, seed, budget)


def anneal(start, vehicle_types, problem, seed, budget, *, neighbor_fn=None):
    if neighbor_fn is None:
        neighbor_fn = make_neighbor
    rng = random.Random(seed)
    current = start
    current_routes = evaluate(current, vehicle_types, problem)
    if current_routes is None:
        raise ValueError("The initial routes are not feasible.")

    instance, roads, markets, indexes = problem
    errors = validate_plan(current_routes, instance, roads, markets, indexes)
    if errors:
        raise ValueError("\n".join(errors))

    initial_cost = calculate_cost(current_routes)
    current_cost = initial_cost
    best_routes = current_routes
    best_cost = initial_cost
    temperature = max(1.0, initial_cost * 0.02)
    cooling = 0.001 ** (1 / budget)

    for _ in range(budget):
        neighbor = neighbor_fn(current, rng, vehicle_types, markets)
        routes = evaluate(neighbor, vehicle_types, problem)

        if routes is not None:
            cost = calculate_cost(routes)
            difference = cost - current_cost

            if difference <= 0 or rng.random() < math.exp(-difference / temperature):
                current = neighbor
                current_cost = cost

                if cost < best_cost:
                    best_cost = cost
                    best_routes = routes

        temperature *= cooling

    best_routes = schedule_departures(best_routes, problem)
    errors = validate_plan(best_routes, instance, roads, markets, indexes)
    if errors:
        raise ValueError("\n".join(errors))

    return initial_cost, best_cost, best_routes


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "small"
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42
    budget = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
    if name not in ("small", "large") or budget < 1:
        raise SystemExit("Usage: py simulated_annealing.py small|large [seed] [budget]")

    problem = load_problem(name)
    vehicle_types, start = load_start(name, problem[0])
    initial_cost, best_cost, routes = anneal(start, vehicle_types, problem, seed, budget)

    result = {
        "instance": name,
        "algorithm": "simulated_annealing",
        "seed": seed,
        "candidate_evaluations": budget,
        "initial_cost_bam": initial_cost,
        "total_cost_bam": best_cost,
        "routes": routes,
    }
    filename = f"annealing_{name}_seed{seed}.json"
    with (DATA_DIR / filename).open("w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
        file.write("\n")

    print(f"Initial cost: {initial_cost:.2f} BAM")
    print(f"Best feasible cost: {best_cost:.2f} BAM")
    print(f"Vehicles used: {len(routes)}")
    print(f"Evaluated candidates: {budget}")
    print(f"Saved data/{filename}")


if __name__ == "__main__":
    main()
