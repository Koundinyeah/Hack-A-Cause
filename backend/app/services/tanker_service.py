from sqlalchemy.orm import Session
from ..db.models import Village, Tanker, TankerRequest, GroundwaterData
from datetime import datetime

def estimate_tanker_demand(db: Session, village_id: int):
    village = db.query(Village).filter(Village.id == village_id).first()
    if not village:
        return 0
    
    # Simple heuristic: population * standard consumption * WSI
    # Standard consumption: 15 liters per person per day (minimum)
    WSI_threshold = 0.4
    if village.water_stress_index < WSI_threshold:
        return 0
    
    demand_liters = village.population * 15 * village.water_stress_index
    return int(demand_liters)

def calculate_request_priority(db: Session, request: TankerRequest):
    village = request.village
    # Priority based on WSI and population size relative to requested volume
    # WSI (0-1) is the primary driver
    # Also consider how long they have been waiting
    waiting_time_hours = (datetime.utcnow() - request.request_date).total_seconds() / 3600
    
    priority_score = (village.water_stress_index * 100) + (village.population / 1000) + (waiting_time_hours * 2)
    return priority_score

def allocate_tankers(db: Session):
    # Fetch all pending requests
    pending_requests = db.query(TankerRequest).filter(TankerRequest.status == "pending").all()
    if not pending_requests:
        return []

    # Update priorities
    for req in pending_requests:
        req.priority_score = calculate_request_priority(db, req)
    
    # Sort by priority
    pending_requests.sort(key=lambda x: x.priority_score, reverse=True)
    
    # Fetch available tankers
    available_tankers = db.query(Tanker).filter(Tanker.status == "available").all()
    
    allocations = []
    
    for req in pending_requests:
        if not available_tankers:
            break
            
        # Find the best tanker (simplification: just the first one or closest if location is implemented)
        # For now, just take the first available one that can fulfill a significant portion
        tanker = available_tankers.pop(0)
        
        req.status = "approved"
        tanker.status = "dispatched"
        
        allocations.append({
            "request_id": req.id,
            "tanker_id": tanker.id,
            "village_name": req.village.name,
            "priority": req.priority_score
        })
        
    db.commit()
    return allocations

def route_optimization_placeholder(village_lat, village_lon, tanker_lat, tanker_lon):
    # This would call GraphHopper, Google Maps, or use a basic OSRM approach
    # For now, return a straight line distance logic dummy
    return {"route": "optimized_path_string", "estimated_time": "30 mins"}
