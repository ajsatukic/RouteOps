import json
import time
from pathlib import Path
from urllib.request import urlopen

from openpyxl import load_workbook


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OSRM_URL = "https://router.project-osrm.org/table/v1/driving/"


def read_locations():
    workbook = load_workbook(DATA_DIR / "bingo_locations.xlsx", read_only=True)
    locations = []

    try:
        sheet = workbook["Lokacije"]

        for row in sheet.iter_rows(
            min_row=8, max_row=108, min_col=2, max_col=9, values_only=True
        ):
            location_id = row[0]
            name = row[2]
            latitude = row[6]
            longitude = row[7]

            # Some coordinates were pasted together into one cell.
            if isinstance(latitude, str) and longitude is None:
                latitude, longitude = latitude.split(",")

            locations.append({
                "id": location_id,
                "name": name,
                "latitude": float(latitude),
                "longitude": float(longitude),
            })
    finally:
        workbook.close()

    if [location["id"] for location in locations] != (
        ["depot"] + [f"bingo_{number:03d}" for number in range(1, 101)]
    ):
        raise ValueError("Expected the depot and 100 markets in workbook order.")

    return locations


def get_block(locations, sources, destinations):
    indexes = sources.copy()
    for index in destinations:
        if index not in indexes:
            indexes.append(index)

    coordinates = []
    for index in indexes:
        location = locations[index]
        coordinates.append(f"{location['longitude']},{location['latitude']}")

    source_positions = ";".join(str(indexes.index(index)) for index in sources)
    destination_positions = ";".join(
        str(indexes.index(index)) for index in destinations
    )

    url = (
        OSRM_URL + ";".join(coordinates)
        + f"?annotations=distance,duration&sources={source_positions}"
        + f"&destinations={destination_positions}"
    )

    with urlopen(url, timeout=60) as response:
        result = json.load(response)

    if result["code"] != "Ok":
        raise ValueError(f"OSRM returned: {result['code']}")

    return result


def save_matrix(filename, size, locations, distances, durations):
    data = {
        "source": "OSRM Table service",
        "locations": locations[:size],
        "distances_m": [row[:size] for row in distances[:size]],
        "durations_s": [row[:size] for row in durations[:size]],
    }

    with (DATA_DIR / filename).open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")

    print(f"Saved data/{filename} ({size} x {size})")


def main():
    locations = read_locations()
    size = len(locations)
    print(f"Loaded locations: {size}")
    distances = [[None] * size for _ in range(size)]
    durations = [[None] * size for _ in range(size)]
    groups = []

    for start in range(0, size, 40):
        groups.append(list(range(start, min(start + 40, size))))

    for sources in groups:
        for destinations in groups:
            print(f"Requesting rows {sources[0]}-{sources[-1]}, "
                  f"columns {destinations[0]}-{destinations[-1]}")
            block = get_block(locations, sources, destinations)

            for row_index, origin in enumerate(sources):
                for column_index, destination in enumerate(destinations):
                    distance = block["distances"][row_index][column_index]
                    duration = block["durations"][row_index][column_index]

                    if distance is None or duration is None:
                        origin_id = locations[origin]["id"]
                        destination_id = locations[destination]["id"]
                        raise ValueError(f"No road connection: {origin_id} -> {destination_id}")

                    distances[origin][destination] = distance
                    durations[origin][destination] = duration

            time.sleep(1.1)

    save_matrix("road_matrix_large.json", size, locations, distances, durations)
    save_matrix("road_matrix_small.json", 21, locations, distances, durations)


if __name__ == "__main__":
    main()
