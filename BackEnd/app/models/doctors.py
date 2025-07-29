# app/models/doctors.py

from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
import enum
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import func
from sqlalchemy.orm import Mapped # 1. Mapped 타입을 임포트합니다.

if TYPE_CHECKING:
    from .user_doctor_access import UserDoctorAccess
    from .doctor_notes import DoctorNote
    from .doctor_user_view_settings import DoctorUserViewSetting

class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class DoctorBase(SQLModel):
    doctor_login_id: str = Field(max_length=255, unique=True, index=True)
    full_name: str = Field(max_length=255)
    valid_license_id: str = Field(max_length=255, unique=True)
    is_verified: bool = Field(default=False)
    email: Optional[str] = Field(max_length=255, default=None, unique=True, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    gender: Optional[Gender] = Field(default=None)
    age: Optional[int] = Field(default=None)

class Doctor(DoctorBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )
    
    # 2. 모든 Relationship의 타입 힌트를 Mapped[...]로 감싸줍니다.
    patient_accesses: Mapped[List["UserDoctorAccess"]] = Relationship(back_populates="doctor_user")
    doctor_notes_written: Mapped[List["DoctorNote"]] = Relationship(back_populates="doctor_for_note")
    user_view_settings: Mapped[Optional["DoctorUserViewSetting"]] = Relationship(back_populates="doctor_settings")


class DoctorCreate(DoctorBase):
    password: str = Field(max_length=255)

class DoctorRead(DoctorBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class DoctorUpdate(SQLModel):
    doctor_login_id: Optional[str] = Field(max_length=255, default=None, unique=True, index=True)
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None, unique=True, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    password: Optional[str] = Field(max_length=255, default=None)