import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def make_market(location, drive_seconds, index):
    name = location["name"].casefold()

    if name.startswith(("minimarket", "dragstor")):
        demand = 250 + 50 * (index % 3)
        service_minutes = 10
        allowed_types = ["van"]
    elif name.startswith(("hipermarket", "tc ", "tržni centar")):
        demand = 1400 + 200 * (index % 3)
        service_minutes = 30
        allowed_types = ["truck"]
    else:
        demand = 650 + 100 * (index % 3)
        service_minutes = 20
        allowed_types = ["van", "truck"]

    if drive_seconds >= 2 * 60 * 60:
        window = [11 * 60, 16 * 60]
    elif drive_seconds < 45 * 60 and index % 2 == 0:
        window = [8 * 60, 11 * 60]
    else:
        window = [9 * 60, 13 * 60]

    return {
        "id": location["id"],
        "name": location["name"],
        "demand_kg": demand,
        "service_minutes": service_minutes,
        "window_minutes": window,
        "allowed_types": allowed_types,
    }


def build_instance(name, market_count, vans, trucks):
    matrix_filename = f"road_matrix_{name}.json"
    with (DATA_DIR / matrix_filename).open(encoding="utf-8") as file:
        road_data = json.load(file)

    locations = road_data["locations"]
    if len(locations) != market_count + 1 or locations[0]["id"] != "depot":
        raise ValueError(f"Unexpected location list in {matrix_filename}")

    markets = []
    for index in range(1, len(locations)):
        drive_seconds = road_data["durations_s"][0][index]
        markets.append(make_market(locations[index], drive_seconds, index))

    instance = {
        "name": f"bingo_{name}",
        "road_matrix_file": matrix_filename,
        "depot": {"id": "depot", "window_minutes": [7 * 60, 19 * 60 + 10]},
        "markets": markets,
        "vehicle_types": {
            "van": {
                "count": vans,
                "capacity_kg": 1300,
                "fixed_cost_bam": 40,
                "cost_per_km_bam": 1.20,
            },
            "truck": {
                "count": trucks,
                "capacity_kg": 6500,
                "fixed_cost_bam": 70,
                "cost_per_km_bam": 1.70,
            },
        },
    }

    filename = f"bingo_instance_{name}.json"
    with (DATA_DIR / filename).open("w", encoding="utf-8") as file:
        json.dump(instance, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(f"Saved data/{filename} ({len(markets)} markets)")


if __name__ == "__main__":
    build_instance("small", 20, vans=5, trucks=6)
    build_instance("large", 100, vans=14, trucks=22)
