from math import hypot
from pathlib import Path


FOLDER = Path(__file__).resolve().parent


def read_solomon(filename):
    lines = (FOLDER / filename).read_text().splitlines()
    vehicle_count, capacity = map(int, lines[4].split())
    points = []
    customers = []

    for line in lines[8:]:
        if line.strip():
            node_id, x, y, demand, ready, due, service = map(int, line.split())
            if node_id != len(points):
                raise ValueError("Unexpected Solomon node order")
            points.append((x, y))
            customers.append((demand, ready, due, service))

    distance = []
    for x, y in points:
        distance.append([hypot(x - a, y - b) for a, b in points])

    fleet = [(capacity, vehicle_count, 0)]
    return customers, fleet, distance, distance


def read_hd(filename):
    lines = (FOLDER / filename).read_text().splitlines()
    rows = [line.split() for line in lines if line.strip()]
    count, type_count = map(int, rows[0])
    fixed_costs = list(map(float, rows[2]))
    capacities = list(map(int, rows[3]))
    counts = list(map(int, rows[4]))
    if len(fixed_costs) != type_count:
        raise ValueError("Unexpected number of vehicle types")

    fleet = list(zip(capacities, counts, fixed_costs))
    end = 5 + count + 1
    customers = [tuple(map(float, row)) for row in rows[5:end]]
    distances = [list(map(float, row)) for row in rows[end:end + count + 1]]
    times = [list(map(float, row)) for row in rows[end + count + 1:]]
    return customers, fleet, distances, times


def main():
    for filename in ("c101.txt", "c201.txt", "r101.txt", "rc201.txt",
                     "C101.100A.txt", "C201.100A.txt"):
        if ".100A" in filename:
            customers, fleet, distances, times = read_hd(filename)
        else:
            customers, fleet, distances, times = read_solomon(filename)

        size = len(customers)
        if size != 101:
            raise ValueError(f"Expected 100 customers plus depot in {filename}")
        for matrix in (distances, times):
            if len(matrix) != size or any(len(row) != size for row in matrix):
                raise ValueError(f"Unexpected matrix dimensions in {filename}")

        print(f"{filename}: {size - 1} customers, "
              f"{len(fleet)} vehicle types, matrices {size}x{size}")


if __name__ == "__main__":
    main()
