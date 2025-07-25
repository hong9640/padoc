from __future__ import annotations
from typing import Optional, List
from datetime import datetime, timezone
from sqlmodel import Field, SQLModel, Relationship
# from .users import User
# from .doctors import Doctor

class DoctorNoteBase(SQLModel):
    note_content: str = Field(nullable=False)

# SQLModel 클래스
class DoctorNote(DoctorNoteBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True) # PK
    patient_id: int = Field(foreign_key="users.id", nullable=False, index=True) 
    doctor_id: int = Field(foreign_key="doctors.id", nullable=False, index=True)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)


    # Relationships (이전과 동일)
    patient: "User" = Relationship(back_populates="doctor_notes")
    doctor: "Doctor" = Relationship(back_populates="doctor_notes")


# Pydantic 모델 (API 요청/응답용)
# api 요청을 받기 위해서는 환자의 의사 둘의 id가 필요합니다.
class DoctorNoteCreate(DoctorNoteBase):
    patient_id: int # NN
    doctor_id: int  # NN

class DoctorNoteRead(DoctorNoteBase):
    id: int
    patient_id: int
    doctor_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class DoctorNoteUpdate(SQLModel):
    # note_content는 업데이트 시 선택 사항이므로 Optional
    note_content: Optional[str] = None