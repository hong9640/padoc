from __future__ import annotations
from typing import Optional, List
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from .user_doctor_access import UserDoctorAccess

# from .doctors import Doctor 
# from .voice_informations import VoiceInformation 
# from .doctor_notes import DoctorNote 
# from .calendar_events import CalendarEvent 


class UserBase(SQLModel):
    user_id: str = Field(max_length=255, unique=True, index=True, nullable=False)
    full_name: str = Field(max_length=255, nullable=False)
    email: Optional[str] = Field(max_length=255, default=None, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)

class User(UserBase, table=True):
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255, nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    doctors: List["Doctor"] = Relationship(back_populates="users", link_model=UserDoctorAccess)
    voice_information: List["VoiceInformation"] = Relationship(back_populates="patient")
    doctor_notes: List["DoctorNote"] = Relationship(back_populates="patient")
    calendar_events: List["CalendarEvent"] = Relationship(back_populates="patient")

class UserCreate(UserBase):
    password: str = Field(max_length=255, nullable=False)

class UserRead(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class UserUpdate(SQLModel):
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    password: str = Field(max_length=255, nullable=False)