from typing import Literal

from pydantic import BaseModel, Field


VehicleType = Literal["van", "truck"]
Algorithm = Literal["annealing", "tabu", "both"]


class Point(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class Market(Point):
    kind: Literal["mini", "super", "hyper"] = "super"
    name: str = Field(default="", max_length=100)
    demand_kg: int | None = Field(default=None, ge=1)
    service_minutes: int | None = Field(default=None, ge=1, le=1440)
    window_minutes: tuple[int, int] | None = None
    allowed_types: list[VehicleType] | None = None


class FleetType(BaseModel):
    count: int = Field(ge=0, le=100)
    capacity_kg: int = Field(gt=0)
    fixed_cost_bam: float = Field(ge=0)
    cost_per_km_bam: float = Field(ge=0)


class CustomRequest(BaseModel):
    depot: Point
    depot_window_minutes: tuple[int, int] = (420, 1150)
    markets: list[Market] = Field(min_length=1, max_length=30)
    van: FleetType = FleetType(
        count=3, capacity_kg=1300, fixed_cost_bam=40, cost_per_km_bam=1.20
    )
    truck: FleetType = FleetType(
        count=2, capacity_kg=6500, fixed_cost_bam=70, cost_per_km_bam=1.70
    )
    algorithm: Algorithm = "annealing"
    seed: int = 42
    budget: int = Field(default=5000, ge=1, le=20000)
