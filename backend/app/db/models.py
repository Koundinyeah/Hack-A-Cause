from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Date
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
import datetime

Base = declarative_base()

class Village(Base):
    __tablename__ = "villages"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    district = Column(String)
    tehsil = Column(String)
    population = Column(Integer)
    latitude = Column(Float)
    longitude = Column(Float)
    water_stress_index = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.datetime.utcnow)

    tanker_requests = relationship("TankerRequest", back_populates="village")

class RainfallData(Base):
    __tablename__ = "rainfall_data"
    id = Column(Integer, primary_key=True, index=True)
    village_id = Column(Integer, ForeignKey("villages.id"))
    date = Column(Date)
    rainfall_mm = Column(Float)
    deviation_percentage = Column(Float)  # Deviation from historical average

class GroundwaterData(Base):
    __tablename__ = "groundwater_data"
    id = Column(Integer, primary_key=True, index=True)
    village_id = Column(Integer, ForeignKey("villages.id"))
    date = Column(Date)
    depth_to_water_level_m = Column(Float)
    trend_slope = Column(Float)

class Tanker(Base):
    __tablename__ = "tankers"
    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String, unique=True)
    capacity_liters = Column(Integer)
    status = Column(String)  # 'available', 'dispatched', 'refilling'
    latitude = Column(Float)
    longitude = Column(Float)
    last_updated = Column(DateTime, default=datetime.datetime.utcnow)

class TankerRequest(Base):
    __tablename__ = "tanker_requests"
    id = Column(Integer, primary_key=True, index=True)
    village_id = Column(Integer, ForeignKey("villages.id"))
    request_date = Column(DateTime, default=datetime.datetime.utcnow)
    requested_volume_liters = Column(Integer)
    status = Column(String)  # 'pending', 'approved', 'rejected', 'delivered'
    priority_score = Column(Float)
    
    village = relationship("Village", back_populates="tanker_requests")
