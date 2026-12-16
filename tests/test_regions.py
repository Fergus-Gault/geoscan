from geoscan.core.interfaces.geometry import Region
from geoscan.core.models import GeoBox, GeoLocation

import pytest


def test_subregion_number():
    top_left = GeoLocation(latitude=52, longitude=-3)
    bottom_right = GeoLocation(latitude=50, longitude=0)
    bounds = GeoBox(top_left=top_left, bottom_right=bottom_right)
    number_of_subregions = 100
    region = Region(None, bounds, number_of_subregions)
    assert len(region.subregions) == number_of_subregions


def test_negative_subregion_number():
    with pytest.raises(ValueError):
        top_left = GeoLocation(latitude=52, longitude=-3)
        bottom_right = GeoLocation(latitude=50, longitude=0)
        bounds = GeoBox(top_left=top_left, bottom_right=bottom_right)
        number_of_subregions = -10
        region = Region(None, bounds, number_of_subregions)


def test_zero_subregion_number():
    with pytest.raises(ValueError):
        top_left = GeoLocation(latitude=52, longitude=-3)
        bottom_right = GeoLocation(latitude=50, longitude=0)
        bounds = GeoBox(top_left=top_left, bottom_right=bottom_right)
        number_of_subregions = 0
        region = Region(None, bounds, number_of_subregions)


def test_invalid_subregion_type():
    with pytest.raises(ValueError):
        top_left = GeoLocation(latitude=52, longitude=-3)
        bottom_right = GeoLocation(latitude=50, longitude=0)
        bounds = GeoBox(top_left=top_left, bottom_right=bottom_right)
        number_of_subregions = float(0.01)
        region = Region(None, bounds, number_of_subregions)
