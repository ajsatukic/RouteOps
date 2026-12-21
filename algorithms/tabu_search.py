import json
import random
from algorithms.route_optimization import optimize
import sys

from algorithms.initial_routes import schedule_departures, DATA_DIR, validate_plan
from algorithms.simulated_annealing import calculate_cost, evaluate, load_problem, load_start, make_neighbor


def optimized_tabu_search(start, vehicle_types, problem, seed, budget):
    return optimize(tabu_search, make_neighbor, calculate_cost, start, vehicle_types,
                    problem, seed, budget)


def tabu_search(start, vehicle_types, problem, seed, budget, *, neighbor_fn=None):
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
    best_cost = initial_cost
    best_routes = current_routes
    tabu_plans = [current]
    tabu_length = 10
    batch_size = 25
    evaluated = 0

    while evaluated < budget:
        selected = None
        selected_routes = None
        selected_cost = float("inf")
        plans_to_try = min(batch_size, budget - evaluated)

        for _ in range(plans_to_try):
            neighbor = neighbor_fn(current, rng, vehicle_types, markets)
            routes = evaluate(neighbor, vehicle_types, problem)
            evaluated += 1

            if routes is None:
                continue

            cost = calculate_cost(routes)

            # A tabu plan is allowed if it improves the best result so far.
            if neighbor in tabu_plans and cost >= best_cost:
                continue

            if cost < selected_cost:
                selected = neighbor
                selected_routes = routes
                selected_cost = cost

        if selected is None:
            continue

        current = selected
        tabu_plans.append(current)
        if len(tabu_plans) > tabu_length:
            tabu_plans.pop(0)

        if selected_cost < best_cost:
            best_cost = selected_cost
            best_routes = selected_routes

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
        raise SystemExit("Usage: py tabu_search.py small|large [seed] [budget]")

    problem = load_problem(name)
    vehicle_types, start = load_start(name, problem[0])
    initial_cost, best_cost, routes = tabu_search(start, vehicle_types, problem, seed, budget)

    result = {
        "instance": name,
        "algorithm": "tabu_search",
        "seed": seed,
        "candidate_evaluations": budget,
        "initial_cost_bam": initial_cost,
        "total_cost_bam": best_cost,
        "routes": routes,
    }
    filename = f"tabu_{name}_seed{seed}.json"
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
