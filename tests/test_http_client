import pytest

from geoscan.core.interfaces.http_client import HTTPClient


def test_invalid_url():
    with pytest.raises(ValueError):
        base_url = 'This is an invalid URL'
        client = HTTPClient(None, base_url=base_url)


def test_valid_url():
    base_url = 'https://pypi.com'
    client = HTTPClient(None, base_url=base_url)
    assert client.base_url == base_url
