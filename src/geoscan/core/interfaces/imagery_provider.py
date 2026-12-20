from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
import logging
from typing import List, Tuple

from geoscan.core.config import Settings
from geoscan.core.rate_limiter import RateLimiter
from geoscan.core.models import GeoBox, ProviderResponse, RequestParams
from geoscan.core.scan_region import ScanRegion
from geoscan.core.interfaces.http_client import HTTPClient

logger = logging.getLogger(__name__)


class Provider(ABC):
    def __init__(self, settings: Settings = None, http_client: HTTPClient = None, rate_limiter: RateLimiter = None, fields: str = None) -> None:
        self.settings = settings if settings is not None else Settings()
        self.http_client = http_client
        self.rate_limiter = rate_limiter
        self.fields = fields

    def fetch(self, city: str = None, params: RequestParams = None, dense_scan: bool = False, dense_scan_multiplier: float | int = 1.0) -> Tuple[List[ProviderResponse], ScanRegion]:
        '''
        Takes in RequestParams as input, this could be derived from
        a shape file or manually. It is then converted into a ScanRegion
        depending on whether it is a dense scan or not. 
        '''

        region = ScanRegion(settings=self.settings, city=city, bounds=params.geobox,
                            dense_scan=dense_scan, dense_scan_multiplier=dense_scan_multiplier)
        results = self._fetch_region_concurrent(region, params)

        return results, region

    @abstractmethod
    def _fetch_subregion(self, geobox: GeoBox, params: RequestParams):
        '''To be implemented by each provider. Sends the request to the provider's API'''
        ...

    def _fetch_region_concurrent(self, region: ScanRegion, params: RequestParams) -> List[ProviderResponse]:
        results = []
        logger.info('Starting concurrent fetching')
        with ThreadPoolExecutor(max_workers=self.settings.max_concurrent_downloads) as executor:
            future_to_fetch = {
                executor.submit(self._fetch_subregion, subregion, params): subregion for subregion in region.subregions
            }

            with tqdm(total=region.num_subregions, desc='Fetching data') as pbar:
                for future in as_completed(future_to_fetch):
                    result = future.result()
                    results.extend(result)

                    pbar.update(1)

        logger.info(f'Retrieved {len(results)} items from region.')

        return results
