from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session

from app.models import User, Subscriber, Location, Antenna
from app.schemas import SubscriberSearchResponse, SubscriberResponse, LocationResponse, AntennaResponse
from app.database import get_db
from app.auth import get_current_user
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/subscribers", tags=["subscribers"])

@router.get("/search")
async def search_subscriber(
    phone: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cherche un abonné par numéro de téléphone et retourne sa position + historique"""

    subscriber = db.query(Subscriber).filter(
        Subscriber.phone_number == phone
    ).first()

    if not subscriber:
        raise HTTPException(status_code=404, detail="Subscriber not found")

    # Dernière localisation
    current_location = db.query(Location).filter(
        Location.subscriber_id == subscriber.id
    ).order_by(Location.timestamp.desc()).first()

    # Antenne connectée
    antenna = None
    if current_location and current_location.antenna_id:
        antenna = db.query(Antenna).filter(
            Antenna.id == current_location.antenna_id
        ).first()

    # Historique (dernières 50 locations)
    location_history = db.query(Location).filter(
        Location.subscriber_id == subscriber.id
    ).order_by(Location.timestamp.desc()).limit(50).all()

    return {
        "subscriber": SubscriberResponse.from_orm(subscriber),
        "current_location": LocationResponse.from_orm(current_location) if current_location else None,
        "antenna": AntennaResponse.from_orm(antenna) if antenna else None,
        "location_history": [LocationResponse.from_orm(loc) for loc in location_history]
    }

@router.get("/")
async def list_subscribers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Liste tous les abonnés de l'utilisateur"""
    subscribers = db.query(Subscriber).filter(
        Subscriber.owner_id == current_user.id
    ).all()
    return [SubscriberResponse.from_orm(s) for s in subscribers]

@router.get("/{subscriber_id}/locations/recent")
async def get_recent_locations(
    subscriber_id: str,
    hours: int = 24,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Récupère les localisations récentes d'un abonné"""

    since = datetime.utcnow() - timedelta(hours=hours)

    locations = db.query(Location).filter(
        Location.subscriber_id == subscriber_id,
        Location.timestamp >= since
    ).order_by(Location.timestamp.desc()).all()

    return [LocationResponse.from_orm(loc) for loc in locations]
