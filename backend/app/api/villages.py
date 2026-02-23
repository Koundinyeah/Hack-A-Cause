from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..db.session import get_db
from ..db.models import Village
from ..services.drought_service import generate_water_stress_index
from pydantic import BaseModel

router = APIRouter(prefix="/villages", tags=["villages"])

class VillageBase(BaseModel):
    name: str
    district: str
    tehsil: str
    population: int
    latitude: float
    longitude: float

class VillageSchema(VillageBase):
    id: int
    water_stress_index: float
    
    class Config:
        orm_mode = True

@router.get("/", response_model=List[VillageSchema])
def get_villages(db: Session = Depends(get_db)):
    return db.query(Village).all()

@router.post("/", response_model=VillageSchema)
def create_village(village: VillageBase, db: Session = Depends(get_db)):
    db_village = Village(**village.dict())
    db.add(db_village)
    db.commit()
    db.refresh(db_village)
    return db_village

@router.post("/{village_id}/calculate-wsi")
def update_village_wsi(village_id: int, db: Session = Depends(get_db)):
    wsi = generate_water_stress_index(db, village_id)
    return {"village_id": village_id, "water_stress_index": wsi}
