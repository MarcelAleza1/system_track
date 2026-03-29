from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from uuid import UUID

# Auth
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: UUID

class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

# Antenna
class AntennaCreate(BaseModel):
    name: str
    carrier: str
    latitude: float
    longitude: float
    coverage_radius: float = 5000
    frequency: str

class AntennaResponse(BaseModel):
    id: UUID
    name: str
    carrier: str
    latitude: float
    longitude: float
    coverage_radius: float
    frequency: str

    class Config:
        from_attributes = True

# Subscriber
class SubscriberCreate(BaseModel):
    phone_number: str
    name: str
    carrier: str

class SubscriberResponse(BaseModel):
    id: UUID
    phone_number: str
    name: str
    carrier: str
    created_at: datetime

    class Config:
        from_attributes = True

# Location
class LocationCreate(BaseModel):
    subscriber_id: UUID
    antenna_id: Optional[UUID] = None
    latitude: float
    longitude: float
    accuracy: float = 0

class LocationResponse(BaseModel):
    id: UUID
    subscriber_id: UUID
    antenna_id: Optional[UUID]
    latitude: float
    longitude: float
    accuracy: float
    timestamp: datetime

    class Config:
        from_attributes = True

# Search response
class SubscriberSearchResponse(BaseModel):
    subscriber: SubscriberResponse
    current_location: Optional[LocationResponse]
    antenna: Optional[AntennaResponse]
    location_history: List[LocationResponse]

    class Config:
        from_attributes = True


class SiteCoordinate(BaseModel):
    name: str
    latitude: float
    longitude: float
    carrier: str
    frequency: str


class KMZUploadResponse(BaseModel):
    filename: str
    saved_points: int
    imported_antennas: int
