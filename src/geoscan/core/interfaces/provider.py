from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

from geoscan.core.config import Settings
from geoscan.core.models import GeoBox, ProviderResponse
from geoscan.core.interfaces.geometry import Region
from geoscan.core.interfaces.http_client import HTTPClient


class Provider(ABC):
    def __init__(self, settings: Settings = None) -> None:
        self.settings = settings

    @abstractmethod
    def fetch(self, geobox: GeoBox) -> ProviderResponse:
        pass

    def _fetch_region_concurrent(self, region: Region):
        with ThreadPoolExecutor(max_workers=self.settings.max_concurrent_downloads) as executor:
            future_to_fetch = {
                executor.submit(self._fetch_subregion, subregion): subregion for subregion in region.subregions
            }
