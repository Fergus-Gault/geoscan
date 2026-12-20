from geoscan.core.interfaces.imagery_provider import Provider
from geoscan.core.interfaces.database_provider import DatabaseProvider
from geoscan.core.config import Settings
from geoscan.core.models import GeoBox, RequestParams

import logging
import osmnx as ox

logger = logging.getLogger(__name__)


class Collector:
    def __init__(self, settings: Settings, provider: Provider, database: DatabaseProvider):
        self.settings = settings if settings is not None else Settings()
        self.provider = provider
        self.database = database

    def collect(self, city: str) -> None:
        if type(city) != str:
            raise TypeError('City must be a string')

        if city.strip().lower() == '':
            raise ValueError('City cannot be empty')

        logger.info('Looking up the boundary for %s', city)
        gdf = ox.geocode_to_gdf(city)

        if gdf is None:
            logger.error(
                'Could not find shape file from city name, check name and spelling and try again.')
            return

        west, south, east, north = gdf.to_crs(epsg=4326).total_bounds
        bounds = GeoBox(west=west, south=south, east=east, north=north)

        params = RequestParams(geobox=bounds, fields=self.provider.fields)
        logger.info('Built parameters for fetching')
        results, region = self.provider.fetch(city=city, params=params)
        self.database.save_scan(region, results)
        logger.info(f'Added city: {region.city} to the database')
        logger.info(f'Added {len(results)} results to the database')
