from geoscan.core.interfaces.imagery_provider import Provider
from geoscan.core.interfaces.http_client import HTTPClient
from geoscan.core.rate_limiter import RateLimiter
from geoscan.core.config import Settings
from geoscan.core.models import GeoBox, RequestParams, ProviderResponse

from dataclasses import replace
from typing import List
import logging
import time

logger = logging.getLogger(__name__)


MAPILLARY_RATE_LIMIT = (10000/60)


class MapillaryProvider(Provider):
    def __init__(self, settings: Settings, http_client: HTTPClient = None, rate_limiter: RateLimiter = None):
        if rate_limiter is None:
            raise AttributeError(
                'Rate limiter not found. Rate limits are required for Mapillary.')
        if (rate_limiter.max_calls/rate_limiter.period) > MAPILLARY_RATE_LIMIT:
            raise ValueError(
                'Rate limit exceeds that of what Mapillary permits. Mapillary has a rate limit of 10k requests per minute.')
        if settings.mapillary_token is None:
            raise ValueError('Access token not found for Mapillary.')

        super().__init__(settings=settings, http_client=http_client,
                         rate_limiter=rate_limiter, fields=settings.mapillary_default_fields)

    def _fetch_subregion(self, geobox: GeoBox, params: RequestParams) -> List[ProviderResponse]:
        '''Fetch and convert the images in one bounding box.'''
        token = self.settings.mapillary_token
        if token is None:
            raise ValueError('Access token not found for Mapillary.')

        query = replace(params, geobox=geobox).to_mapillary()
        query['access_token'] = token.get_secret_value()

        try:
            self.rate_limiter.acquire()
            response = self.http_client.get(endpoint='images', params=query)
        except Exception as e:
            logger.warning(f'Request failed for subregion: {e}')
            return []

        if response is None:
            logger.info('No response from request')
            return []

        logger.debug('Received a Mapillary response for %s', geobox)
        time.sleep(0.1)
        return [ProviderResponse.from_mapillary(image) for image in response['data']]
