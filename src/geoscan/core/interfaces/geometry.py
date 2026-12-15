from src.geoscan.core.models import GeoBounds, GeoLocation
from src.geoscan.core.config import Settings


class Region:
    def __init__(self, settings: Settings, bounds: GeoBounds):
        self.settings = settings
        self.bounds = bounds

    