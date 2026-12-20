
import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class RegionRecord(Base):
    '''Region table for SQLAlchemy databases'''
    __tablename__ = 'regions'

    # Unique ID per region
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # Name of the city which was scanned
    city = Column(String, nullable=False)
    # Date and time of scanning, default assumes it is added at the time of scanning
    scanned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    # Start and end capture dates if supplied
    start_captured_at = Column(DateTime, nullable=True, default=None)
    end_captured_at = Column(DateTime, nullable=True, default=None)
    # Boolean indicating if the scan was a dense scan
    dense_scan = Column(Boolean, nullable=False, default=False)
    # Relationship with all images in the region, images are deleted with the region
    images = relationship('Image', back_populates='region',
                          cascade='all, delete-orphan')


class Image(Base):
    '''Images table for SQLAlchemy databases'''
    __tablename__ = 'images'

    # Unique ID per image
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    region_id = Column(String, ForeignKey('regions.id'), nullable=False)
    # ID provided for the image by the source
    id_at_source = Column(String, nullable=True)
    # Latitude and longitude coordinates of the image
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    # When was the image captured at according to the source
    source_captured_at = Column(DateTime, nullable=True)
    # URL for the image and when it was last fetched (some sources have time limited URLs)
    url = Column(String, nullable=True)
    url_fetched_at = Column(DateTime, nullable=True)
    # Origin of the image
    source = Column(String, nullable=False)
    # Region where the image comes from
    region = relationship('RegionRecord', back_populates='images')
