from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid
import enum

from app.database import Base

class RoleEnum(str, enum.Enum):
    ADMIN = "admin"
    OPERATOR = "operator"
    VIEWER = "viewer"

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    password_hash = Column(String(255))
    role = Column(SQLEnum(RoleEnum), default=RoleEnum.VIEWER)
    created_at = Column(DateTime, default=datetime.utcnow)

    subscribers = relationship("Subscriber", back_populates="owner")
    locations = relationship("Location", back_populates="user")

class Antenna(Base):
    __tablename__ = "antennas"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), index=True)
    carrier = Column(String(50))
    latitude = Column(Float)
    longitude = Column(Float)
    coverage_radius = Column(Float, default=5000)  # meters
    frequency = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    locations = relationship("Location", back_populates="antenna")

class Subscriber(Base):
    __tablename__ = "subscribers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone_number = Column(String(20), unique=True, index=True)
    name = Column(String(100))
    carrier = Column(String(50))
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="subscribers")
    locations = relationship("Location", back_populates="subscriber", cascade="all, delete-orphan")

class Location(Base):
    __tablename__ = "locations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subscriber_id = Column(UUID(as_uuid=True), ForeignKey("subscribers.id"))
    antenna_id = Column(UUID(as_uuid=True), ForeignKey("antennas.id"), nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    latitude = Column(Float)
    longitude = Column(Float)
    accuracy = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    subscriber = relationship("Subscriber", back_populates="locations")
    antenna = relationship("Antenna", back_populates="locations")
    user = relationship("User", back_populates="locations")

class KMZFile(Base):
    __tablename__ = "kmz_files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String(255))
    description = Column(Text)
    geom_data = Column(JSONB)  # Store parsed geometry
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    uploaded_at = Column(DateTime, default=datetime.utcnow)
