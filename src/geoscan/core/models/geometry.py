from dataclasses import dataclass


@dataclass(frozen=True)
class GeoLocation:
    latitude: float
    longitude: float


@dataclass(frozen=True)
class GeoBounds:
    north: float
    south: float
    east: float
    west: float
