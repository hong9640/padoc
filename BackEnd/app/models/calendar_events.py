# calendar_events.py
from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, date, timezone 
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import func 
from sqlalchemy import Column, ForeignKey, Integer 
if TYPE_CHECKING:
    from .users import User

class CalendarEventBase(SQLModel):
    """
    CalendarEvent의 기본 Pydantic 스키마.
    API 요청/응답 시 공통적으로 사용되는 필드를 정의하며, 
    Field 속성을 최대한 여기에 집중합니다.
    """
    event_date: date 
    patient_id: int 


class CalendarEvent(CalendarEventBase, table=True):
    """
    MySQL의 'calendar_events' 테이블에 매핑되는 SQLModel.
    환자의 캘린더 이벤트 정보를 저장합니다.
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
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), 
        sa_column_kwargs={"onupdate": func.now()}, 
        nullable=False
    )

    patient: User = Relationship(back_populates="calendar_events")


class CalendarEventCreate(CalendarEventBase):
    """
    새로운 CalendarEvent를 생성할 때 사용되는 Pydantic 모델.
    CalendarEventBase의 필드를 모두 상속받습니다.
    """
    pass


class CalendarEventRead(CalendarEventBase):
    """
    CalendarEvent 정보를 읽어올 때 (API 응답) 사용되는 Pydantic 모델.
    ID와 타임스탬프 필드를 포함합니다.
    """
    id: int
    created_at: datetime
    updated_at: datetime

    # Pydantic v2 호환성을 위한 설정
    model_config = {
        "from_attributes": True
    }


class CalendarEventUpdate(SQLModel):
    """
    CalendarEvent 정보를 부분적으로 업데이트할 때 사용되는 Pydantic 모델.
    """
    event_date: Optional[date] = Field(default=None)