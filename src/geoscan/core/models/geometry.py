from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class GeoLocation:
    latitude: float
    longitude: float

    def __str__(self):
        return f'{self.latitude}, {self.longitude}'


@dataclass(frozen=True, kw_only=True)
class GeoBox:
    '''Geographic bounds in decimal degrees (WGS84).'''

    west: float
    south: float
    east: float
    north: float

    @property
    def width(self) -> float:
        return self.east - self.west

    @property
    def height(self) -> float:
        return self.north - self.south


@dataclass(frozen=True)
class GeoPoly:
    points: List[GeoLocation]
