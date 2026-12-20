from geoscan.core.config import Settings
from geoscan.core.utils import is_valid_url

import requests
from requests.adapters import HTTPAdapter
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class HTTPClient:
    def __init__(self, settings: Settings = None, base_url: str = None, headers: Dict = {}) -> None:
        self.settings = settings if settings is not None else Settings()
        self.base_url = base_url
        if not is_valid_url(base_url):
            raise ValueError(
                'Base URL must be an HTTPS URL with a domain name')
        self.headers = headers

        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        session = requests.Session()
        adapter = HTTPAdapter(
            pool_connections=self.settings.max_concurrent_downloads,
            pool_maxsize=self.settings.max_concurrent_downloads * 4,
            max_retries=1
        )
        session.mount('http://', adapter)
        session.mount('https://', adapter)
        return session

    def _build_url(self, endpoint: str = None) -> str:
        if endpoint.startswith('http'):
            return endpoint
        return f'{self.base_url}/{endpoint.lstrip('/')}'

    def _handle_response(self, response: requests.Response) -> Any:
        try:
            response.raise_for_status()
            return response.json()
        except requests.HTTPError as e:
            raise Exception(
                f'Request failed with status: {response.status_code}: {e}')
        except requests.RequestException as e:
            raise Exception(f'Network error: {e}')

    def get(self, endpoint: str, params: Dict) -> Any:
        url = self._build_url(endpoint)
        try:
            response = self.session.get(
                url, params=params, timeout=self.settings.request_timeout)
            return self._handle_response(response)
        except requests.RequestException as e:
            raise Exception(f'Network error: {e}')
