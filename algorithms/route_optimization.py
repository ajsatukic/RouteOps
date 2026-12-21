import random

from algorithms.initial_routes import check_route, schedule_departures, validate_plan


def nearest(problem):
    _, roads, markets, indices = problem
    distances = roads["distances_m"]
    return {
        x: sorted((y for y in markets if x != y),
                  key=lambda y: distances[indices[x]][indices[y]])[:8]
        for x in markets
    }


def guided(plan, rng, types, markets, nearby, fallback):
    # Keep half the proposals unrestricted. Never score trial insertions here.
    if rng.random() < 0.5:
        return fallback(plan, rng, types, markets)
    if not any(plan):
        return [row[:] for row in plan]
    positions = {x: (a, i) for a, row in enumerate(plan) for i, x in enumerate(row)}
    x = rng.choice(tuple(positions))
    a, i = positions[x]
    options = []
    for y in nearby[x]:
        b, j = positions[y]
        if types[b] not in markets[x]["allowed_types"]:
            continue
        if a == b and i < j:
            j -= 1
        for k in (j, j + 1):
            if (a, i) != (b, k):
                options.append((b, k))
    if not options:
        return fallback(plan, rng, types, markets)
    b, k = rng.choice(options)
    result = [row[:] for row in plan]
    result[b].insert(k, result[a].pop(i))
    return result


def eliminate(routes, problem, seed, reserve, cost):
    """Try short routes first. Commit only complete, improving repairs."""
    rng = random.Random(seed + 10000)
    used = 0
    while used < reserve and len(routes) > 1:
        sources = list(range(len(routes)))
        rng.shuffle(sources)
        sources.sort(key=lambda k: len(routes[k]["stops"]))
        progress = used
        for source in sources:
            if used >= reserve:
                break
            trial = routes.copy()
            stops = trial.pop(source)["stops"][:]
            rng.shuffle(stops)
            for stop in stops:
                # Try every insertion position in random order until feasible.
                positions = [(k, j) for k, row in enumerate(trial)
                             for j in range(len(row["stops"]) + 1)]
                rng.shuffle(positions)
                inserted = False
                for k, j in positions:
                    if used >= reserve:
                        break
                    row = trial[k]
                    path = row["stops"][:]
                    path.insert(j, stop)
                    used += 1
                    new, _ = check_route(path, row["vehicle_type"], *problem)
                    if new is not None:
                        new["vehicle_id"] = row["vehicle_id"]
                        trial[k] = new
                        inserted = True
                        break
                if not inserted:
                    break
            else:
                if used == reserve:
                    break
                used += 1  # Score the completed plan, including rejected repairs.
                if cost(trial) < cost(routes):
                    routes = trial
                    break
        if used == progress:
            break
    return schedule_departures(routes, problem)



def optimize(solver, fallback, cost, start, types, problem, seed, budget):
    """Reserve 5% (rounded down). Solomon vehicle priority is encoded in cost."""
    if budget < 1:
        raise ValueError("Budget must be positive.")
    nearby = nearest(problem)
    reserve = budget // 20

    def propose(plan, rng, vehicle_types, markets):
        return guided(plan, rng, vehicle_types, markets, nearby, fallback)

    initial, _, routes = solver(start, types, problem, seed, budget - reserve,
                                neighbor_fn=propose)
    if reserve and len(routes) > 1:
        routes = eliminate(routes, problem, seed, reserve, cost)
    errors = validate_plan(routes, *problem)
    if errors:
        raise ValueError("\n".join(errors))
    return initial, cost(routes), routes
