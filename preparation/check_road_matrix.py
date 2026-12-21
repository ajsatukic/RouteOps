import json


with open("data/pilot_road_matrix.json", encoding="utf-8") as file:
    matrix_data = json.load(file)

location_indexes = {}

for index, location in enumerate(matrix_data["locations"]):
    location_id = location["id"]
    location_indexes[location_id] = index

origin = "hadzici"
destination = "depot"

row = location_indexes[origin]
column = location_indexes[destination]

distance_m = matrix_data["distances_m"][row][column]
duration_s = matrix_data["durations_s"][row][column]

distance_km = distance_m / 1000
duration_min = duration_s / 60

print(f"Leg: {origin} -> {destination}")
print(f"Distance: {distance_km:.2f} km")
print(f"Travel time: {duration_min:.2f} minutes")