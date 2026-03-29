from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.models import Antenna, Location, Subscriber
from app.schemas import AntennaCreate, AntennaResponse, LocationCreate, LocationResponse
from app.database import get_db
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api", tags=["antennas", "locations"])

@router.post("/antennas", response_model=AntennaResponse)
async def create_antenna(
    antenna: AntennaCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crée une nouvelle antenne téléphonique"""
    new_antenna = Antenna(
        name=antenna.name,
        carrier=antenna.carrier,
        latitude=antenna.latitude,
        longitude=antenna.longitude,
        coverage_radius=antenna.coverage_radius,
        frequency=antenna.frequency
    )

    db.add(new_antenna)
    db.commit()
    db.refresh(new_antenna)

    return {
        "id": new_antenna.id,
        "name": new_antenna.name,
        "carrier": new_antenna.carrier,
        "latitude": antenna.latitude,
        "longitude": antenna.longitude,
        "coverage_radius": new_antenna.coverage_radius,
        "frequency": new_antenna.frequency
    }

@router.get("/antennas", response_model=list[AntennaResponse])
async def list_antennas(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Liste toutes les antennes"""
    antennas = db.query(Antenna).all()
    results = []
    for antenna in antennas:
        results.append({
            "id": antenna.id,
            "name": antenna.name,
            "carrier": antenna.carrier,
            "latitude": antenna.latitude or 0,
            "longitude": antenna.longitude or 0,
            "coverage_radius": antenna.coverage_radius,
            "frequency": antenna.frequency
        })
    return results

@router.post("/locations", response_model=LocationResponse)
async def create_location(
    location: LocationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crée une nouvelle localisation pour un abonné"""

    subscriber = db.query(Subscriber).filter(
        Subscriber.id == location.subscriber_id
    ).first()

    if not subscriber:
        raise HTTPException(status_code=404, detail="Subscriber not found")

    new_location = Location(
        subscriber_id=location.subscriber_id,
        antenna_id=location.antenna_id,
        user_id=current_user.id,
        latitude=location.latitude,
        longitude=location.longitude,
        accuracy=location.accuracy
    )

    db.add(new_location)
    db.commit()
    db.refresh(new_location)

    return LocationResponse.from_orm(new_location)

@router.get("/subscribers/{subscriber_id}/location-stream")
async def get_location_stream(
    subscriber_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Récupère la localisation actuelle d'un abonné (pour WebSocket streaming)"""

    location = db.query(Location).filter(
        Location.subscriber_id == subscriber_id
    ).order_by(Location.timestamp.desc()).first()

    if not location:
        raise HTTPException(status_code=404, detail="Location not found")

    return LocationResponse.from_orm(location)
