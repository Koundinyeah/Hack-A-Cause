from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..db.session import get_db
from ..db.models import Tanker, TankerRequest
from ..services.tanker_service import allocate_tankers, estimate_tanker_demand
from pydantic import BaseModel

router = APIRouter(prefix="/tankers", tags=["tankers"])

class TankerBase(BaseModel):
    plate_number: str
    capacity_liters: int
    status: str
    latitude: float
    longitude: float

class TankerSchema(TankerBase):
    id: int
    
    class Config:
        orm_mode = True

class AllocationResponse(BaseModel):
    request_id: int
    tanker_id: int
    village_name: str
    priority: float

@router.get("/", response_model=List[TankerSchema])
def get_tankers(db: Session = Depends(get_db)):
    return db.query(Tanker).all()

@router.post("/allocate", response_model=List[AllocationResponse])
def trigger_allocation(db: Session = Depends(get_db)):
    allocations = allocate_tankers(db)
    return allocations

@router.post("/requests")
def create_tanker_request(village_id: int, volume: int, db: Session = Depends(get_db)):
    db_request = TankerRequest(village_id=village_id, requested_volume_liters=volume, status="pending")
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request
