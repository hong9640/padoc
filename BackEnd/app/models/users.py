# app/models/users.py
from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import func
from sqlalchemy.orm import Mapped
from pydantic import model_validator
import enum

if TYPE_CHECKING:
    from .user_doctor_access import UserDoctorAccess
    from .voice_informations import VoiceInformation
    from .doctor_notes import DoctorNote
    from .calendar_events import CalendarEvent

class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class UserBase(SQLModel):
    user_id: str = Field(max_length=255, unique=True, index=True)
    full_name: str = Field(max_length=255)
    email: Optional[str] = Field(max_length=255, default=None, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    gender: Optional[Gender] = Field(default=None)
    age: Optional[int] = Field(default=None)

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )

    user_doctor_accesses: Mapped[List["UserDoctorAccess"]] = Relationship(back_populates="patient_user")
    voice_informations: Mapped[List["VoiceInformation"]] = Relationship(back_populates="patient")
    doctor_notes_received: Mapped[List["DoctorNote"]] = Relationship(back_populates="patient_for_note")
    calendar_events: Mapped[List["CalendarEvent"]] = Relationship(back_populates="patient")

class UserCreate(UserBase):
    password: str = Field(max_length=255)
    @model_validator(mode='before')
    @classmethod
    def move_phone_to_phone_number(cls, data):
        # 입력 데이터(data)가 딕셔너리이고 'phone' 키를 가지고 있다면,
        if isinstance(data, dict) and 'phone' in data:
            # 'phone' 키의 값을 'phone_number' 키로 옮기고, 기존 'phone' 키는 제거합니다.
            data['phone_number'] = data.pop('phone', None)
        return data

class UserRead(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class UserUpdate(SQLModel):
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None)
    phone_number: Optional[str] = Field(alias='phone', max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    password: Optional[str] = Field(max_length=255, default=None)

# 맨 마지막의 model_rebuild() 호출을 제거합니다.
