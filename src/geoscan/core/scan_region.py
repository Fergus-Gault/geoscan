from itertools import pairwise

from geoscan.core.models.orm_models import RegionRecord
from geoscan.core.models import GeoBox
from geoscan.core.config import Settings
from geoscan.core.maths import find_best_subregions
from typing import List, Optional

import numpy as np
import logging

logger = logging.getLogger(__name__)


class ScanRegion:
    def __init__(self,
                 settings: Settings = None,
                 city: str = None,
                 bounds: GeoBox = None,
                 num_subregions: Optional[int] = None,
                 dense_scan: bool = False,
                 dense_scan_multiplier: float | int = 1.0) -> None:
        '''
        The region class takes the bounds that have been calculated from the input
        and generates subregions used for collecting data.
        '''
        self.settings = settings if settings is not None else Settings()
        self.city = city
        self.bounds = bounds
        self.dense_scan = dense_scan

        # Use default subregions unless otherwise specified
        self.num_subregions = self.settings.subregions if num_subregions is None else num_subregions
        if type(self.num_subregions) != int or self.num_subregions <= 0:
            raise ValueError('Subregions must be an integer greater than 1.')

        if type(dense_scan) != bool:
            raise ValueError('Dense scan option must be True or False.')
        if type(dense_scan_multiplier) not in (float, int) or dense_scan_multiplier <= 0:
            raise ValueError('Dense scan multiplier cannot be less than zero')

        # Increase the number of subregions if using dense scanning.
        if dense_scan:
            self.num_subregions *= dense_scan_multiplier

        self.subregions: List[GeoBox] = self._generate_subregions()

    def _generate_subregions(self) -> List[GeoBox]:
        '''
        Generates subregions for the region.
        Subregions are used for interacting with the providers
        so that over large areas, there is an even distribution
        of data returned.

        Returns:
            List[GeoBox] - A list of GeoBox objects, describing the
            latitude and longitude coordinates of each subretion.
        '''

        nx, ny = find_best_subregions(
            self.num_subregions, self.bounds.width, self.bounds.height)
        if nx <= 0 or ny <= 0:
            raise ValueError('Invalid number of subregions.')

        longitude_edges = np.linspace(
            self.bounds.west, self.bounds.east, nx + 1)
        latitude_edges = np.linspace(
            self.bounds.north, self.bounds.south, ny + 1)

        subregions = [
            GeoBox(west=west, south=south, east=east, north=north)
            for west, east in pairwise(longitude_edges)
            for north, south in pairwise(latitude_edges)
        ]

        logger.info(f'Successfully generated {len(subregions)} subregions.')

        return subregions

    def to_sqlalchemy(self) -> RegionRecord:
        return RegionRecord(
            city=self.city,
            dense_scan=self.dense_scan
        )
