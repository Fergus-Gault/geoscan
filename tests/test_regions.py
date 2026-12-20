import pytest

from geoscan.core.config import Settings
from geoscan.core.scan_region import ScanRegion
from geoscan.core.models import GeoBox


@pytest.fixture
def bounds():
    return GeoBox(west=-3, south=50, east=0, north=52)


@pytest.fixture
def settings():
    return Settings(_env_file=None, subregions=6)


@pytest.mark.parametrize('count', [1, 7, 100])
def test_explicit_count_overrides_settings(bounds, settings, count):
    region = ScanRegion(settings=settings, bounds=bounds, num_subregions=count)

    assert len(region.subregions) == count


def test_grid_covers_bounds_using_configured_count(bounds, settings):
    region = ScanRegion(settings=settings, bounds=bounds)
    expected = {
        GeoBox(west=west, south=south, east=west + 1, north=south + 1)
        for west in (-3, -2, -1)
        for south in (50, 51)
    }

    assert len(region.subregions) == settings.subregions
    assert set(region.subregions) == expected


@pytest.mark.parametrize(('dense_scan', 'expected_count'), [(False, 6), (True, 12)])
def test_dense_scan_multiplier(bounds, settings, dense_scan, expected_count):
    region = ScanRegion(
        settings=settings,
        bounds=bounds,
        dense_scan=dense_scan,
        dense_scan_multiplier=2,
    )

    assert len(region.subregions) == expected_count


@pytest.mark.parametrize('count', [-10, 0, 0.5, 6.0, '6', True])
def test_rejects_invalid_subregion_count(bounds, settings, count):
    with pytest.raises(ValueError, match='Subregions must be an integer'):
        ScanRegion(settings=settings, bounds=bounds, num_subregions=count)


@pytest.mark.parametrize('multiplier', [0, -1, '2', True])
def test_rejects_invalid_dense_scan_multiplier(bounds, settings, multiplier):
    with pytest.raises(ValueError, match='Dense scan multiplier'):
        ScanRegion(settings=settings, bounds=bounds, dense_scan=True, dense_scan_multiplier=multiplier)


def test_rejects_non_boolean_dense_scan(bounds, settings):
    with pytest.raises(ValueError, match='Dense scan option must be True or False'):
        ScanRegion(settings=settings, bounds=bounds, dense_scan=1)
