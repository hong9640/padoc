# app/models/user_doctor_access.py

from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import func, UniqueConstraint
from sqlalchemy import Column, ForeignKey, Integer
import enum
from sqlalchemy.orm import Mapped # 1. Mapped 타입을 임포트합니다.

if TYPE_CHECKING:
    from .users import User
    from .doctors import Doctor

class ConnectionStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    TERMINATED = "terminated"

class UserDoctorAccessBase(SQLModel):
    patient_id: int
    doctor_id: int
    status: ConnectionStatus = Field(default=ConnectionStatus.PENDING)

class UserDoctorAccess(UserDoctorAccessBase, table=True):
    __tablename__ = "user_doctor_access"
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(sa_column=Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True))
    doctor_id: int = Field(sa_column=Column(Integer, ForeignKey("doctor.id", ondelete="CASCADE"), nullable=False, index=True))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )
    __table_args__ = (UniqueConstraint("patient_id", "doctor_id", name="uq_patient_doctor_access"),)

    # 2. 모든 Relationship의 타입 힌트를 Mapped[...]로 감싸줍니다.
    patient_user: Mapped["User"] = Relationship(back_populates="user_doctor_accesses")
    doctor_user: Mapped["Doctor"] = Relationship(back_populates="patient_accesses")

class UserDoctorAccessCreate(UserDoctorAccessBase):
    pass

class UserDoctorAccessRead(UserDoctorAccessBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class UserDoctorAccessUpdate(SQLModel):
    status: ConnectionStatus
