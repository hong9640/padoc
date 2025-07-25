from __future__ import annotations
from typing import Optional, List
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from pydantic import model_validator, ValidationError
from .user_doctor_access import UserDoctorAccess

# from .users import User
# from .doctor_notes import DoctorNote
# from .calendar_events import CalendarEvent


class DoctorBase(SQLModel):
    user_id: str = Field(max_length=255, nullable=False, description="의사 계정 아이디 (로그인용)")
    full_name: str = Field(max_length=255, nullable=False, description="의사 전체 이름 (전문적인 이름)")
    valid_license_id: str = Field(max_length=255, unique=True, nullable=False, description="유효한 의사 면허 코드")
    is_verified: bool = Field(default=False, nullable=False, description="의사 인증 여부")
    email: Optional[str] = Field(max_length=255, default=None, index=True, description="의사 이메일 주소 (선택 사항)")
    phone_number: Optional[str] = Field(max_length=20, default=None, description="의사 전화번호 (선택 사항)")
    address: Optional[str] = Field(max_length=500, default=None, description="의사 주소 (선택 사항)")

class Doctor(DoctorBase, table=True):
    
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255, nullable=False, description="클라이언트가 입력할 평문 비밀번호")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)

    user: "User" = Relationship(back_populates="doctor_profile")
    users: List["User"] = Relationship(back_populates="doctors", link_model=UserDoctorAccess)
    doctor_notes: List["DoctorNote"] = Relationship(back_populates="doctor")
    calendar_events: List["CalendarEvent"] = Relationship(back_populates="doctor")

class DoctorCreate(DoctorBase):
    password: str = Field(max_length=255, nullable=False, description="클라이언트가 입력할 평문 비밀번호")

class DoctorRead(DoctorBase):
    id: int
    user_id: str
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class DoctorUpdate(SQLModel):
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    password: str = Field(max_length=255, nullable=False, description="클라이언트가 입력할 평문 비밀번호")
