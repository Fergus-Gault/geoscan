from geoscan.core.interfaces.provider import Provider
from geoscan.core.interfaces.http_client import HTTPClient
from geoscan.core.rate_limiter import RateLimiter
from geoscan.core.config import Settings
from geoscan.core.models import GeoBox, RequestParams, ProviderResponse

from typing import List
import logging

logger = logging.getLogger(__name__)


MAPILLARY_RATE_LIMIT = (10000/60)


class MapillaryProvider(Provider):
    def __init__(self, settings: Settings, http_client: HTTPClient = None, rate_limiter: RateLimiter = None):
        if rate_limiter is None:
            raise AttributeError(
                'Rate limiter not found. Rate limits are required for Mapillary.')
        if (rate_limiter.max_calls/rate_limiter.period) >= MAPILLARY_RATE_LIMIT:
            raise ValueError(
                'Rate limit exceeds that of what Mapillary permits. Mapillary has a rate limit of 10k requests per minute.')
        if settings.mapillary_token is None:
            raise ValueError('Access token not found for Mapillary.')

        super().__init__(settings=settings, http_client=http_client, rate_limiter=rate_limiter)

    def _fetch_subregion(self, geobox: GeoBox, params: RequestParams) -> List[ProviderResponse]:
        '''
        Takes in a GeoBox and request parameters
        It adds the mapillary access token to the parameters
        and converts them to mapillary's format.

        Each response is converted into a standard format, and returned
        as a list of responses.
        '''
        params.add_geobox(geobox)
        params.add_access_token(self.settings.mapillary_token)
        params = params.to_mapillary()

        response_data = []
        next_cursor = None

        while True:
            if next_cursor:
                params['after'] = next_cursor

            try:
                self.rate_limiter.acquire()
                response = self.http_client.get(
                    endpoint='images', params=params)
                if response is None:
                    # TODO: Determine if this ever actually executes
                    logger.info('No response from request')
            except Exception as e:
                logger.warning(f'Request failed for subregion: {e}')
                break

            response = ProviderResponse(response)

            response_data.extend(response)

            next_cursor = response.cursors.next
            if not next_cursor or response.is_empty:
                break

        return response_data
