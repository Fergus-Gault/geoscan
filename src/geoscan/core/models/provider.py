from geoscan.core.models import GeoBox

from dataclasses import dataclass

from typing import Optional


@dataclass(frozen=True)
class ProviderResponse:
    pass


@dataclass
class RequestParams:
    access_token: str
    geobox: GeoBox
    fields: str
    panorama: bool = False
    start_captured_at: Optional[str]
    end_captured_at: Optional[str]
    limit: int = 10

    def to_mapillary(self):
        params = {
            'fields': self.fields,
            'bbox': self.geobox.to_str(),
            'is_pano': self.panorama,
            'limit': self.limit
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

    def add_access_token(self, access_token: str):
        if type(access_token) != str:
            raise TypeError('Access token must be a string.')
        self.access_token = access_token
