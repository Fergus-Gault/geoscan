from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
import logging
from typing import List

from geoscan.core.config import Settings
from geoscan.core.rate_limiter import RateLimiter
from geoscan.core.models import GeoBox, ProviderResponse
from geoscan.core.interfaces.geometry import Region
from geoscan.core.interfaces.http_client import HTTPClient

logger = logging.getLogger(__name__)


class Provider(ABC):
    def __init__(self, settings: Settings = None, http_client: HTTPClient = None, rate_limiter: RateLimiter = None) -> None:
        self.settings = settings
        self.http_client = http_client
        self.rate_limiter = rate_limiter

    def fetch(self, geobox: GeoBox, params: RequestParams = None, dense_scan: bool = False, dense_scan_multiplier: float | int = 1.0) -> List[ProviderResponse]:
        '''
        Takes in GeoBox as input, this could be derived from
        a shape file or manually. It is then converted into a Region
        depending on whether it is a dense scan or not. 
        '''

        region = Region(settings=self.settings, bounds=geobox,
                        dense_scan=dense_scan, dense_scan_multiplier=dense_scan_multiplier)

        results = self._fetch_region_concurrent(region, params)

        # Maybe not correct location to do this, but I believe the results would be a list of lists
        # of response data, this should then convert it into a 1D list
        results = results.flatten()

        return results

    @abstractmethod
    def _fetch_subregion(self, geobox: GeoBox, params: RequestParams):
        '''To be implemented by each provider. Sends the request to the provider's API'''
        pass

    def _fetch_region_concurrent(self, region: Region, params: RequestParams) -> List:
        results = []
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
