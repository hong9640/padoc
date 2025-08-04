# user_doctor_access.py
from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel 
from sqlalchemy import func, UniqueConstraint 
from sqlalchemy import Column, ForeignKey, Integer 
import enum
if TYPE_CHECKING:
    from .users import User 
    from .doctors import Doctor 


class ConnectionStatus(str, enum.Enum):
    PENDING = "pending"    
    APPROVED = "approved"  
    REJECTED = "rejected"  
    TERMINATED = "terminated" 


class UserDoctorAccessBase(SQLModel):
    """
    UserDoctorAccess의 기본 Pydantic 스키마.
    API 요청/응답 시 공통적으로 사용되는 필드를 정의합니다.
    """
    patient_id: int 
    doctor_id: int
    status: ConnectionStatus = Field(default=ConnectionStatus.PENDING) 


class UserDoctorAccess(UserDoctorAccessBase, table=True):
    """
    MySQL의 'user_doctor_access' 테이블에 매핑되는 SQLModel.
    환자와 의사 간의 N:M 관계를 정의하고 연결 상태를 관리합니다.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(
        sa_column=Column(
            Integer, # 컬럼의 SQLAlchemy 타입
            ForeignKey("user.id", ondelete="CASCADE"), # ForeignKey 객체를 직접 정의하며 ondelete 지정
            nullable=False,
            index=True
        )
    )
    # !!! 수정 부분: doctor_id !!!
    # Field의 foreign_key와 ondelete 대신 sa_column을 사용하여 ForeignKey 명시
    doctor_id: int = Field(
        sa_column=Column(
            Integer, # 컬럼의 SQLAlchemy 타입
            ForeignKey("doctor.id", ondelete="CASCADE"), # ForeignKey 객체를 직접 정의하며 ondelete 지정
            nullable=False,
            index=True
        )
    )
    
    # created_at: table=True 모델에 정의.
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    
    # updated_at: table=True 모델에 정의
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), 
        sa_column_kwargs={"onupdate": func.now()}, 
        nullable=False
    )

    # --- 복합 유니크 제약 조건 ---
    # (patient_id, doctor_id) 쌍은 테이블 내에서 유일해야 합니다.
    # 위의 쌍이 절대로 중복되면 안되서 아래의 코드가 필요합니다.
    __table_args__ = (
        UniqueConstraint("patient_id", "doctor_id", name="uq_patient_doctor_access"),
    )

    # --- 관계 정의 ---
    patient_user: User = Relationship(back_populates="user_doctor_accesses")
    doctor_user: Doctor = Relationship(back_populates="patient_accesses")


class UserDoctorAccessCreate(UserDoctorAccessBase):
    """
    새로운 UserDoctorAccess 관계를 생성할 때 사용되는 Pydantic 모델.
    status는 기본값이 있으므로 필수적으로 포함하지 않아도 됩니다.
    """
    pass


class UserDoctorAccessRead(UserDoctorAccessBase):
    """
    UserDoctorAccess 관계 정보를 읽어올 때 (API 응답) 사용되는 Pydantic 모델.
    ID와 타임스탬프 필드를 포함합니다.
    """
    id: int
    created_at: datetime
    updated_at: datetime 

    # Pydantic v2 호환성을 위한 설정
    model_config = {
        "from_attributes": True
    }


class UserDoctorAccessUpdate(SQLModel):
    """
    UserDoctorAccess 관계의 상태를 업데이트할 때 사용되는 Pydantic 모델.
    모든 필드는 선택 사항이며, 기본값은 None입니다.
    """
    status: ConnectionStatus 