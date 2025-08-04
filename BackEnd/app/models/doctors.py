# doctors.py
from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
import enum
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import func

# 다른 모델들을 임포트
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
    """
    MySQL의 'doctors' 테이블에 매핑되는 SQLModel.
    의사 계정 정보를 저장합니다.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255, nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), 
        sa_column_kwargs={"onupdate": func.now()}, 
        nullable=False
    )
    # Relationship은 객체 간의 관계 정의
    # List 가 붙는 이유는 Doctor하나 당 여러개의 UserDoctorAccess가 올 수 있기 때문.
    patient_accesses: List["UserDoctorAccess"] = Relationship(
        back_populates="doctor_user" 
    )
    doctor_notes_written: List["DoctorNote"] = Relationship(
        back_populates="doctor_for_note"
    )
    user_view_settings: Optional["DoctorUserViewSetting"] = Relationship(
        back_populates="doctor_settings"
    )


class DoctorCreate(DoctorBase):
    """
    새로운 의사 계정 생성 시 사용되는 Pydantic 모델.
    비밀번호는 생성 시에만 필요합니다.
    """
    password: str = Field(max_length=255, nullable=False)

class DoctorRead(DoctorBase):
    """
    의사 계정 정보를 읽어올 때 (API 응답) 사용되는 Pydantic 모델.
    ID와 타임스탬프 필드를 포함하며, 비밀번호는 제외됩니다.
    """
    id: int
    created_at: datetime
    updated_at: datetime
    # 아래의 코드는 데이터베이스에서 조회한 객체를 변환하여 json 응답을 받게 합니다.
    # Pydantic 모델의 역할인데 sqlmodel이 pydantic모델의 역할도 할 수 있기에 쓸 수 있습니다.
    model_config = {
        "from_attributes": True
    }

class DoctorUpdate(SQLModel):
    """
    의사 계정 정보를 부분적으로 업데이트할 때 사용되는 Pydantic 모델.
    모든 필드는 선택 사항이며, 기본값은 None입니다.
    """
    doctor_login_id: Optional[str] = Field(max_length=255, default=None, unique=True, index=True)
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None, unique=True, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    password: Optional[str] = Field(max_length=255, default=None)