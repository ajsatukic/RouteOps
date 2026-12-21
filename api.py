import json
import random
from functools import lru_cache
from pathlib import Path
from threading import Lock
from time import monotonic, sleep
from urllib.error import URLError
from urllib.request import urlopen
from typing import Annotated, Literal

from fastapi import Body, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from preparation.build_instances import make_market
from custom_instance import CustomRequest, Point
from preparation.prepare_benchmarks import BENCHMARKS, load_benchmark, make_start
from experiments.run_benchmark_experiments import objective, start_with_available_vehicles
from algorithms.initial_routes import read_data
from algorithms.simulated_annealing import optimized_anneal as anneal, load_problem, load_start
from algorithms.tabu_search import optimized_tabu_search as tabu_search


app = FastAPI(title="RouteOps")
app.mount("/ui", StaticFiles(directory=Path(__file__).resolve().with_name("routeops_ui")), name="ui")


def build_schedule(route, problem, points=None):
    _, roads, markets, indexes = problem
    previous = 0
    departure = route["start_minutes"]
    schedule = []

    for market_id in route["stops"]:
        index = indexes[market_id]
        market = markets[market_id]
        if points is None:
            location = roads["locations"][index]
            coordinates = {"latitude": location["latitude"], "longitude": location["longitude"]}
        else:
            coordinates = points[index]
        arrival = departure + roads["durations_s"][previous][index] / 60
        window_start, window_end = market["window_minutes"]
        service_start = max(arrival, window_start)
        departure = service_start + market["service_minutes"]

        schedule.append({
            "market_id": market_id,
            "name": market["name"],
            **coordinates,
            "arrival_minutes": arrival,
            "window_minutes": [window_start, window_end],
            "unloading_start_minutes": service_start,
            "departure_minutes": departure,
        })
        previous = index

    return schedule


@app.get("/api/solve")
def solve(
    algorithm: Literal["annealing", "tabu"] = "annealing",
    seed: int = 42,
    budget: int = Query(default=5000, ge=1, le=20000),
    instance: Literal["small", "large"] = "small",
):
    problem = load_problem(instance)
    vehicle_types, start = load_start(instance, problem[0])

    solver = anneal if algorithm == "annealing" else tabu_search
    initial_cost, best_cost, routes = solver(start, vehicle_types, problem, seed, budget)

    for route in routes:
        route["schedule"] = build_schedule(route, problem)

    vehicle_counts = {}
    for route in routes:
        vehicle_type = route["vehicle_type"]
        vehicle_counts[vehicle_type] = vehicle_counts.get(vehicle_type, 0) + 1

    return {
        "instance": instance,
        "algorithm": algorithm,
        "seed": seed,
        "evaluated_candidates": budget,
        "feasible": True,
        "initial_cost_bam": round(initial_cost, 2),
        "total_cost_bam": round(best_cost, 2),
        "vehicle_counts": vehicle_counts,
        "depot": problem[1]["locations"][0],
        "routes": routes,
    }


BENCHMARK_FILES = {filename: family for filename, family, _, _ in BENCHMARKS}


def benchmark_coordinates(filename):
    # The HD files use the corresponding Solomon customer coordinates.
    solomon_filename = filename.split(".")[0].lower() + ".txt"
    path = Path(__file__).resolve().parent / "benchmarks" / solomon_filename

    points = []
    for line in path.read_text().splitlines()[8:]:
        if line.strip():
            fields = line.split()
            points.append({"x": int(fields[1]), "y": int(fields[2])})

    return points


@app.get("/api/benchmarks")
def list_benchmarks():
    return [{"id": filename, "family": family} for filename, family in BENCHMARK_FILES.items()]


@app.get("/api/benchmarks/{filename}/solve")
def solve_benchmark(
    filename: str,
    algorithm: Literal["annealing", "tabu"] = "annealing",
    seed: int = 42,
    budget: int = Query(default=5000, ge=1, le=20000),
):
    if filename not in BENCHMARK_FILES:
        raise HTTPException(status_code=404, detail="Unknown benchmark")

    family = BENCHMARK_FILES[filename]
    problem = load_benchmark(filename, family)
    initial_routes = make_start(problem, family)
    vehicle_types, start = start_with_available_vehicles(initial_routes, problem[0])

    solver = anneal if algorithm == "annealing" else tabu_search
    _, _, routes = solver(start, vehicle_types, problem, seed, budget)
    points = benchmark_coordinates(filename)
    plotted_routes = []

    for route in routes:
        plotted_routes.append({
            "vehicle_id": route["vehicle_id"],
            "vehicle_type": route["vehicle_type"],
            "load": route["load_kg"],
            "distance": route["distance_km"],
            "start_time": route["start_minutes"],
            "return_time": route["return_minutes"],
            "schedule": build_schedule(route, problem, points),
        })

    return {
        "instance": filename,
        "family": family,
        "algorithm": algorithm,
        "seed": seed,
        "evaluated_candidates": budget,
        "feasible": True,
        "vehicles": len(routes),
        "initial_objective": round(objective(initial_routes, family), 2),
        "objective": round(objective(routes, family), 2),
        "objective_kind": "distance" if family == "solomon" else "cost",
        "depot": points[0],
        "routes": plotted_routes,
    }


@app.get("/", include_in_schema=False)
def demo_page():
    return FileResponse(Path(__file__).resolve().with_name("demo.html"))


road_request_lock = Lock()
last_road_request = 0.0


def request_osrm(url):
    global last_road_request

    with road_request_lock:
        wait = 1.1 - (monotonic() - last_road_request)
        if wait > 0:
            sleep(wait)
        last_road_request = monotonic()
        try:
            with urlopen(url, timeout=12) as response:
                result = json.load(response)
        except (URLError, TimeoutError, ValueError) as error:
            raise HTTPException(status_code=502, detail="OSRM is unavailable") from error

    return result


@lru_cache(maxsize=128)
def fetch_road_geometry(coordinates):
    coordinate_text = ";".join(f"{longitude},{latitude}" for longitude, latitude in coordinates)
    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        + coordinate_text
        + "?overview=full&geometries=geojson"
    )

    result = request_osrm(url)

    if result.get("code") != "Ok" or not result.get("routes"):
        raise HTTPException(status_code=502, detail="OSRM route unavailable")

    return result["routes"][0]["geometry"]


@app.get("/api/road-geometry")
def road_geometry(
    instance: Literal["small", "large"],
    stops: str = Query(min_length=1, max_length=1000),
):
    roads = read_data(f"road_matrix_{instance}.json")
    depot = roads["locations"][0]
    locations = {point["id"]: point for point in roads["locations"][1:]}
    stop_ids = stops.split(",")

    if len(stop_ids) != len(set(stop_ids)) or any(key not in locations for key in stop_ids):
        raise HTTPException(status_code=400, detail="Invalid market list")

    points = [depot] + [locations[key] for key in stop_ids] + [depot]
    coordinates = tuple((point["longitude"], point["latitude"]) for point in points)
    return fetch_road_geometry(coordinates)


def check_window(window):
    start, end = window
    if not 0 <= start <= end <= 1440:
        raise HTTPException(status_code=422, detail="Invalid time window")


def load_custom_problem(request):
    check_window(request.depot_window_minutes)
    locations = [{"id": "depot", "name": "Depo", **request.depot.model_dump()}]
    market_types = {"mini": "Minimarket", "super": "Supermarket", "hyper": "Hipermarket"}

    for index, market in enumerate(request.markets, start=1):
        if market.window_minutes is not None:
            check_window(market.window_minutes)
        if market.allowed_types == []:
            raise HTTPException(status_code=422, detail=f"Market {index}: choose an allowed vehicle type")
        locations.append({
            "id": f"market_{index}",
            "name": market.name or f"{market_types[market.kind]} {index}",
            "latitude": market.latitude,
            "longitude": market.longitude,
        })

    coordinates = [(point["longitude"], point["latitude"]) for point in locations]
    if len(set(coordinates)) != len(coordinates):
        raise HTTPException(status_code=422, detail="Choose different map points for each location")
    coordinate_text = ";".join(f"{longitude},{latitude}" for longitude, latitude in coordinates)
    url = ("https://router.project-osrm.org/table/v1/driving/"
           + coordinate_text + "?annotations=distance,duration")
    result = request_osrm(url)

    if result.get("code") != "Ok" or not result.get("distances") or not result.get("durations"):
        raise HTTPException(status_code=502, detail="OSRM matrix unavailable")

    for matrix in (result["distances"], result["durations"]):
        if len(matrix) != len(locations) or any(len(row) != len(locations) for row in matrix):
            raise HTTPException(status_code=502, detail="Incomplete OSRM matrix")
        if any(value is None for row in matrix for value in row):
            raise HTTPException(status_code=422, detail="Some locations are not connected by road")

    roads = {"locations": locations, "distances_m": result["distances"],
             "durations_s": result["durations"]}
    rng = random.Random(request.seed)
    markets = {}
    indexes = {"depot": 0}

    for index, market in enumerate(request.markets, start=1):
        location = locations[index]
        # Reuse the same market defaults, choosing the variation by seed.
        default_location = {"id": location["id"], "name": market_types[market.kind]}
        data = make_market(default_location, roads["durations_s"][0][index], rng.randrange(6))
        data["name"] = location["name"]
        for key in ("demand_kg", "service_minutes", "window_minutes", "allowed_types"):
            value = getattr(market, key)
            if value is not None:
                data[key] = value
        markets[data["id"]] = data
        indexes[data["id"]] = index

    instance = {
        "depot": {"window_minutes": request.depot_window_minutes},
        "markets": list(markets.values()),
        "vehicle_types": {"van": request.van.model_dump(), "truck": request.truck.model_dump()},
    }
    return instance, roads, markets, indexes


@app.post("/api/custom/solve")
def solve_custom(request: CustomRequest):
    problem = load_custom_problem(request)
    try:
        initial_routes = make_start(problem, "custom")
    except ValueError as error:
        return {"feasible": False, "detail": str(error)}

    vehicle_types, start = start_with_available_vehicles(initial_routes, problem[0])
    choices = ("annealing", "tabu") if request.algorithm == "both" else (request.algorithm,)
    plans = []
    for name in choices:
        solver = anneal if name == "annealing" else tabu_search
        initial_cost, cost, routes = solver(start, vehicle_types, problem, request.seed, request.budget)
        counts = {}
        for route in routes:
            route["schedule"] = build_schedule(route, problem)
            kind = route["vehicle_type"]
            counts[kind] = counts.get(kind, 0) + 1
        plans.append({
            "instance": "custom",
            "algorithm": name,
            "seed": request.seed,
            "evaluated_candidates": request.budget,
            "feasible": True,
            "initial_cost_bam": round(initial_cost, 2),
            "total_cost_bam": round(cost, 2),
            "vehicle_counts": counts,
            "routes": routes,
            "depot": problem[1]["locations"][0],
        })

    return {"feasible": True, "plans": plans, "markets": problem[0]["markets"]}


@app.post("/api/custom/road-geometry")
def custom_road_geometry(
    points: Annotated[list[Point], Body(min_length=3, max_length=32)],
):
    if points[0] != points[-1]:
        raise HTTPException(status_code=422, detail="The route must return to the depot")
    coordinates = tuple((point.longitude, point.latitude) for point in points)
    return fetch_road_geometry(coordinates)
