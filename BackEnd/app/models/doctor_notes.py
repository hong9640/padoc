# doctor_notes.py
from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
from sqlmodel import Field, SQLModel, Relationship
from sqlalchemy import Column, ForeignKey, Integer 
from sqlalchemy import func
if TYPE_CHECKING:
    from .users import User 
    from .doctors import Doctor 

class DoctorNoteBase(SQLModel):
    """
    DoctorNote의 기본 Pydantic 스키마.
    API 요청/응답 시 공통적으로 사용되는 필드를 정의하며, 
    Field 속성을 최대한 여기에 집중합니다.
    """
    patient_id: int 
    doctor_id: int 
    note_content: str 


class DoctorNote(DoctorNoteBase, table=True):
    """
    MySQL의 'doctor_notes' 테이블에 매핑되는 SQLModel.
    의사가 환자에게 남기는 코멘트 정보를 저장합니다.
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
    # 수정 부분: doctor_id
    doctor_id: int = Field(
        sa_column=Column(
            Integer, # 컬럼의 SQLAlchemy 타입
            ForeignKey("doctor.id", ondelete="CASCADE"), # ForeignKey 객체를 직접 정의하며 ondelete 지정
            nullable=False,
            index=True
        )
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), 
        sa_column_kwargs={"onupdate": func.now()}, 
        nullable=False
    )

    # Relationships 
    patient_for_note: User = Relationship(back_populates="doctor_notes_received")
    doctor_for_note: Doctor = Relationship(back_populates="doctor_notes_written")


class DoctorNoteCreate(DoctorNoteBase):
    """
    새로운 DoctorNote를 생성할 때 사용되는 Pydantic 모델.
    DoctorNoteBase의 필드를 모두 상속받습니다.
    """
    pass 


class DoctorNoteRead(DoctorNoteBase):
    """
    DoctorNote 정보를 읽어올 때 (API 응답) 사용되는 Pydantic 모델.
    ID와 타임스탬프 필드를 포함합니다.
    """
    id: int
    created_at: datetime
    updated_at: datetime 

    # Pydantic v2 호환성을 위한 설정
    model_config = {
        "from_attributes": True
    }

class DoctorNoteUpdate(SQLModel):
    """
    DoctorNote 정보를 부분적으로 업데이트할 때 사용되는 Pydantic 모델.
    note_content만 업데이트 가능하도록 Optional로 정의합니다.
    """
    note_content: Optional[str] = Field(default=None)