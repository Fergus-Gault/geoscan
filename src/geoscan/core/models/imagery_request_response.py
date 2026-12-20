from geoscan.core.models import GeoBox, GeoLocation
from geoscan.core.models.orm_models import Image
from dataclasses import dataclass

from typing import Optional, Any, Type

from datetime import UTC, datetime


def _parse_capture_time(value: str | None) -> datetime | None:
    if value is None:
        return None

    timestamp = datetime.fromisoformat(value.strip())
    if timestamp.tzinfo is None:
        raise ValueError('Capture timestamps must include a timezone')

    return timestamp.astimezone(UTC)


@dataclass(frozen=True)
class ProviderResponse:

    id_at_source: str
    location: GeoLocation
    captured_at: int | str | None
    source: str
    url: str
    next_cursor: str = None

    @classmethod
    def from_mapillary(cls, response: Any) -> ProviderResponse:
        id_at_source = response.get('id', '')

        geometry = response.get('computed_geometry', {})
        _coordinates = geometry.get('coordinates', (0.0, 0.0))
        location = GeoLocation(_coordinates[0], _coordinates[1])

        captured_at = response.get('captured_at')
        source = 'mapillary'
        url = response.get('thumb_1024_url', '')
        next_cursor = response.get('paging', {}).get(
            'cursors', {}).get('after')

        return cls(
            id_at_source=id_at_source,
            location=location,
            captured_at=captured_at,
            source=source,
            url=url,
            next_cursor=next_cursor
        )

    def to_query(self, database_t: Type) -> Any:
        from geoscan.database import SQLAlchemyProvider

        databases = {SQLAlchemyProvider: self.to_sqlalchemy()}
        if database_t not in databases.keys():
            raise TypeError('Invalid database type from response.')
        conversion = databases.get(database_t)
        return conversion()

    def to_sqlalchemy(self) -> Image:
        if isinstance(self.captured_at, int):
            captured_at = datetime.fromtimestamp(
                self.captured_at / 1000, tz=UTC)
        else:
            captured_at = _parse_capture_time(self.captured_at or None)

        return Image(
            id_at_source=self.id_at_source,
            lat=self.location.latitude,
            lng=self.location.longitude,
            source_captured_at=captured_at,
            url=self.url or None,
            source=self.source,
        )


@dataclass
class RequestParams:
    geobox: GeoBox
    fields: str
    panorama: bool = False
    start_captured_at: Optional[str] = None
    end_captured_at: Optional[str] = None
    limit: int = 3

    def __post_init__(self) -> None:
        start = _parse_capture_time(self.start_captured_at)
        end = _parse_capture_time(self.end_captured_at)

        if start is not None and end is not None and start > end:
            raise ValueError(
                'start_captured_at must be on or before end_captured_at')

        self.start_captured_at = start.isoformat() if start is not None else None
        self.end_captured_at = end.isoformat() if end is not None else None

    def to_mapillary(self):
        bounds = self.geobox
        params = {
            'fields': self.fields,
            'bbox': f'{bounds.west},{bounds.south},{bounds.east},{bounds.north}',
            'is_pano': str(self.panorama),
            'limit': str(self.limit)
        }

        if self.start_captured_at is not None:
            params['start_captured_at'] = self.start_captured_at
        if self.end_captured_at is not None:
            params['end_captured_at'] = self.end_captured_at
        return params

    def add_geobox(self, geobox: GeoBox):
        if type(geobox) != GeoBox:
            raise TypeError('GeoBox must be of GeoBox type')
        self.geobox = geobox
