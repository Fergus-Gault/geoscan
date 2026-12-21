from geoscan.core.interfaces.database_provider import DatabaseProvider
from geoscan.core.utils import is_valid_url
from geoscan.core.models import ProviderResponse
from geoscan.core.scan_region import ScanRegion
from geoscan.database.orm_models import Base, Image, RegionRecord

import sqlalchemy as sqa
from sqlalchemy.orm import Session, sessionmaker
from typing import Generic, TypeVar, List, Any
import logging


logger = logging.getLogger(__name__)

T = TypeVar('T')


class SQLAlchemyProvider(DatabaseProvider):
    def __init__(self, url: str = None) -> None:
        self.url = url
        self.engine = None
        self.session = None
        self.regions = None
        self.images = None
        self.connect()

    def connect(self) -> None:
        self.engine = sqa.create_engine(url=self.url)
        Base.metadata.create_all(self.engine)

        SessionLocal = sessionmaker(bind=self.engine)
        self.session = SessionLocal()

        self.regions = RegionRepo(session=self.session)
        self.images = ImageRepo(session=self.session)

    def disconnect(self) -> None:
        self.engine.dispose()

    def add(self, data: Any) -> None:
        '''Add data either invidually or in bulk depending on data type'''
        ...

    def save_scan(self, region: ScanRegion, results: List[ProviderResponse]) -> None:
        region_record = RegionRecord(
            city=region.city,
            dense_scan=region.dense_scan,
            images=[
                Image(
                    id_at_source=result.id_at_source,
                    lat=result.location.latitude,
                    lng=result.location.longitude,
                    source_captured_at=result.captured_at_utc,
                    url=result.url or None,
                    source=result.source,
                )
                for result in results
            ],
        )

        try:
            self.session.add(region_record)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise


class BaseRepo(Generic[T]):
    def __init__(self, session: Session, table: type[T]):
        self.session = session
        self.table = table

    def get_by_id(self, obj_id: str) -> T | None:
        return self.session.get(self.table, obj_id)

    def get_all(self) -> List[T]:
        stmt = sqa.select(self.table)
        return list(self.session.scalars(stmt).all())

    def add(self, obj: T) -> bool:
        try:
            self.session.add(obj)
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            logger.warning(f'Failed to add object to database: {e}')
            return False

    def add_all(self, objs: List[T]) -> bool:
        try:
            self.session.add_all(objs)
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            logger.warning(f'Failed to add objects to database: {e}')
            return False

    def delete(self, obj_id: str) -> bool:
        obj = self.get_by_id(obj_id=obj_id)
        if not obj:
            return False
        try:
            self.session.delete(obj)
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            logger.warning(f'Failed to delete object from database: {e}')
            return False


class RegionRepo(BaseRepo[RegionRecord]):
    def __init__(self, session: Session):
        super().__init__(session=session, table=RegionRecord)

    def get_by_city(self, city: str) -> List[T]:
        if city is None or type(city) != str:
            raise TypeError('City must be a string')
        stmt = sqa.select(self.table).where(self.table.city == city)
        return list(self.session.scalars(stmt).all())


class ImageRepo(BaseRepo[Image]):
    def __init__(self, session: Session):
        super().__init__(session=session, table=Image)

    def get_by_region(self, region_id: str) -> List[T]:
        if region_id is None or type(region_id) != str:
            raise TypeError('Region ID must be provided')

        stmt = sqa.select(self.table).where(self.table.region_id == region_id)
        return list(self.session.scalars(stmt).all())

    def update_url(self, image_id: str, url: str) -> None:
        if not is_valid_url(url):
            raise ValueError(f'"{url}" is not a valid URL')

        image = self.get_by_id(image_id)
        if image is None:
            raise ValueError(f'Image {image_id} not found')

        image.url = url
        self.session.commit()
