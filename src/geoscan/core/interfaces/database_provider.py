from typing import Any, Protocol, List
from geoscan.core.scan_region import ScanRegion
from geoscan.core.models import ProviderResponse


class DatabaseProvider(Protocol):

    def connect(self) -> None:
        '''Connect to the database.'''
        ...

    def disconnect(self) -> None:
        '''Disconnect from the database.'''
        ...

    def add(self, data: Any) -> None:
        '''Add a database entry.'''
        ...

    def save_scan(self, region: ScanRegion, results: List[ProviderResponse]):
        '''Save scan results to the database'''
        ...

    def update(self, id: int, data: Any) -> None:
        '''Update a database entry.'''
        ...

    def remove(self, id: int) -> None:
        '''Remove a database entry.'''
        ...

    def get(self, id: int) -> Any | None:
        '''Retrieve a database entry.'''
        ...
