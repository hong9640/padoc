# users.py
from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import func # onupdate에서 func.now() 사용을 위해 임포트
import enum

# 다른 모델들을 임포트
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
    username: str = Field(max_length=255, unique=True, index=True) 
    full_name: str = Field(max_length=255)
    email: Optional[str] = Field(max_length=255, default=None, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    gender: Optional[Gender] = Field(default=None)
    age: Optional[int] = Field(default=None)

class User(UserBase, table=True):
    """
    MySQL의 'users' 테이블에 매핑되는 SQLModel.
    사용자 계정 정보 (환자/보호자)를 저장합니다.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255, nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), 
        sa_column_kwargs={"onupdate": func.now()}, 
        nullable=False
    )

    user_doctor_accesses: List["UserDoctorAccess"] = Relationship(
        back_populates="patient_user" 
    )
    voice_informations: List["VoiceInformation"] = Relationship(back_populates="patient") 
    doctor_notes_received: List["DoctorNote"] = Relationship(back_populates="patient_for_note")
    calendar_events: List["CalendarEvent"] = Relationship(back_populates="patient")

class UserCreate(UserBase):
    """
    새로운 사용자 계정 생성 시 사용되는 Pydantic 모델.
    비밀번호는 생성 시에만 필요합니다.
    """
    password: str = Field(max_length=255, nullable=False)

class UserRead(UserBase):
    """
    사용자 계정 정보를 읽어올 때 (API 응답) 사용되는 Pydantic 모델.
    ID와 타임스탬프 필드를 포함하며, 비밀번호는 제외됩니다.
    """
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }

class UserUpdate(SQLModel):
    """
    사용자 계정 정보를 부분적으로 업데이트할 때 사용되는 Pydantic 모델.
    모든 필드는 선택 사항이며, 기본값은 None입니다.
    """
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None) 
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    password: Optional[str] = Field(max_length=255, default=None)