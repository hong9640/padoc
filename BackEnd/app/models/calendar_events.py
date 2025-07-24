from typing import Optional, List
from datetime import datetime, date, timezone # date 타입 임포트
from sqlmodel import Field, Relationship, SQLModel


class CalendarEventBase(SQLModel):
    event_date: date = Field(nullable=False, description="이벤트가 발생하는 날짜 (시간 정보 없음)")
    is_booked: bool = Field(default=False, nullable=False, description="해당 날짜가 예약되었는지/취소되었는지 (true: 예약됨, false: 취소됨)")
    notes: Optional[str] = Field(default=None, description="이벤트에 대한 추가 설명")


class CalendarEvent(CalendarEventBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(foreign_key="users.id", nullable=False, index=True)
    doctor_id: int = Field(foreign_key="doctors.id", nullable=False, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)

    patient: "User" = Relationship(back_populates="calendar_events")
    doctor: "Doctor" = Relationship(back_populates="calendar_events")


class CalendarEventCreate(CalendarEventBase):
    patient_id: int
    doctor_id: int


class CalendarEventRead(CalendarEventBase):
    id: int
    patient_id: int
    doctor_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CalendarEventUpdate(SQLModel):
    is_booked: Optional[bool] = Field(default=None, description="예약 상태 변경")
    notes: Optional[str] = Field(default=None, description="이벤트 설명 변경")