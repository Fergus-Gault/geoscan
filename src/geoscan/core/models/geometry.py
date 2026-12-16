from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class GeoLocation:
    latitude: float
    longitude: float

    def __str__(self):
        return f'{self.latitude}, {self.longitude}'


@dataclass(frozen=True)
class GeoBox:
    top_left: GeoLocation
    bottom_right: GeoLocation

    @property
    def width(self):
        return self.bottom_right.longitude - self.top_left.longitude

    @property
    def height(self):
        return self.top_left.latitude - self.bottom_right.latitude

    def __str__(self):
        return f'{self.top_left}, {self.bottom_right}'


@dataclass(frozen=True)
class GeoPoly:
    points: List[GeoLocation]
