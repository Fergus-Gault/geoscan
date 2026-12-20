from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file='.env',
        env_prefix='GEOSCAN_',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    # API
    mapillary_token: SecretStr | None = None

    # Storage
    data_dir: Path = Path('data')
    database_url: str = 'sqlite:///data/geoscan.db'

    # Collection
    default_provider: str = 'mapillary'
    max_concurrent_downloads: int = Field(default=5, ge=1)
    mapillary_default_fields: str = 'id, captured_at, thumb_1024_url, computed_geometry, computed_rotation'

    # Logging
    log_level: str = 'INFO'

    # Geometry
    subregions: int = 5000

    # Network
    request_timeout: int = 3
