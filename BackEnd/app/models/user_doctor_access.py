from __future__ import annotations
from typing import Optional, List
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel, Enum
import enum


class ConnectionStatus(str, enum.Enum):
    PENDING = "pending"  
    APPROVED = "approved"
    REJECTED = "rejected"
    TERMINATED = "terminated" 


class UserDoctorAccess(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    patient_id: int = Field(foreign_key="users.id", nullable=False, index=True)
    doctor_id: int = Field(foreign_key="doctors.id", nullable=False, index=True)

    status: ConnectionStatus = Field(default=ConnectionStatus.PENDING, nullable=False)
    # 의사가 환자 리스트의 순서를 정렬하기 위한 필드 (nullable)
    ordered_position: Optional[int] = Field(default=None) 

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)


class UserDoctorAccessCreate(SQLModel):
    patient_id: int
    doctor_id: int
    status: Optional[ConnectionStatus] = Field(default=ConnectionStatus.PENDING)
    ordered_position: Optional[int] = Field(default=None) # 추가

class UserDoctorAccessRead(SQLModel):
    id: int
    patient_id: int
    doctor_id: int
    status: ConnectionStatus
    ordered_position: Optional[int] # 추가
    created_at: datetime
    updated_at: datetime # 추가

    class Config:
        from_attributes = True

class UserDoctorAccessUpdate(SQLModel):
    status: Optional[ConnectionStatus] = None
    ordered_position: Optional[int] = None # 추가