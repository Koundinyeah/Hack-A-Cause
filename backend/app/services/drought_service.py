import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from datetime import date, timedelta
from ..db.models import RainfallData, GroundwaterData, Village

def calculate_rainfall_deviation(db: Session, village_id: int):
    # Fetch historical rainfall for the last 5 years (mock historical if needed)
    # For now, let's assume deviation is stored or calculated against a constant baseline
    # In a real system, we'd compare current season vs historical average
    rainfall_records = db.query(RainfallData).filter(RainfallData.village_id == village_id).all()
    if not rainfall_records:
        return 0.0
    
    # Calculate average rainfall
    avg_rainfall = np.mean([r.rainfall_mm for r in rainfall_records])
    # Placeholder: Assuming the last record is the current one
    current_rainfall = rainfall_records[-1].rainfall_mm
    
    # Simple deviation formula
    deviation = ((current_rainfall - avg_rainfall) / avg_rainfall) * 100 if avg_rainfall > 0 else 0
    return deviation

def calculate_groundwater_trend(db: Session, village_id: int):
    groundwater_records = db.query(GroundwaterData).filter(GroundwaterData.village_id == village_id).order_by(GroundwaterData.date).all()
    if len(groundwater_records) < 2:
        return 0.0
    
    # Using simple linear regression slope as trend
    y = [g.depth_to_water_level_m for g in groundwater_records]
    x = list(range(len(y)))
    slope, _ = np.polyfit(x, y, 1)
    
    return slope # Positive slope means depth is increasing (level is falling)

def generate_water_stress_index(db: Session, village_id: int):
    rainfall_dev = calculate_rainfall_deviation(db, village_id)
    gw_trend = calculate_groundwater_trend(db, village_id)
    
    # Normalize and Weight:
    # Rainfall Dev: -100 (complete drought) to 100 (excess)
    # GW Trend: Increase in depth is bad.
    
    # Score component for rainfall: -0.5 weight. Penalty for negative deviation.
    rainfall_score = max(0, -rainfall_dev) * 0.5 
    
    # Score component for GW: Positive slope is bad. 0.5 weight.
    gw_score = max(0, gw_trend) * 10.0 # Scaling slope to meaningful score
    
    wsi = (rainfall_score + gw_score) / 100.0 # Normalized to roughly 0-1
    wsi = min(1.0, wsi)
    
    # Update village WSI
    village = db.query(Village).filter(Village.id == village_id).first()
    if village:
        village.water_stress_index = wsi
        db.commit()
    
    return wsi
