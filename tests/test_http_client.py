import pytest

from geoscan.core.interfaces.http_client import HTTPClient


@pytest.mark.parametrize('base_url', [
    'This is an invalid URL',
    'http://pypi.com',
    'https://pypicom',
    'https://bad_host.example.com',
    'https://bad..example.com',
    'https://-bad.example.com',
    'https://pypi.com\n',
])
def test_invalid_url(base_url):
    with pytest.raises(ValueError):
        HTTPClient(None, base_url=base_url)


@pytest.mark.parametrize('base_url', [
    'https://pypi.com',
    'https://graph.mapillary.com',
    'https://api-v2.Example.COM',
])
def test_valid_url(base_url):
    client = HTTPClient(None, base_url=base_url)
    assert client.base_url == base_url
