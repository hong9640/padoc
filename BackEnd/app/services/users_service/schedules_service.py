import os
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Depends, status
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Union, List
from app.models.accounts import Account
from app.models.patients import Patient, PatientCreate, PatientRead
from app.models.doctors import Doctor, DoctorCreate, DoctorRead
from sqlmodel import select
from sqlalchemy.orm import selectinload
from app.models import Patient, PatientCreate, Doctor, DoctorCreate # DoctorCreate 임포트 확인
from app.db import get_session
from app.schemas.profile import UpdateProfileRequest
from app.models.enums import UserRoleEnum
from sqlalchemy.exc import IntegrityError
from app.schemas.profile import PatientWithAccountId, DoctorWithAccountId
from app.models import CalendarEvent
from app.schemas.schedule import ScheduleDate, ScheduleCreate


async def get_schedules_by_patient_id(db: AsyncSession, patient_id: int) -> List[CalendarEvent]:
    """환자 ID로 모든 스케줄을 조회하고, 날짜순으로 정렬하여 반환합니다."""
    statement = (
        select(CalendarEvent)
        .where(CalendarEvent.patient_id == patient_id)
        .order_by(CalendarEvent.event_date.asc())
    )
    result = await db.execute(statement)
    schedules = result.scalars().all()
    return schedules


async def create_schedule(
    db: AsyncSession, 
    patient_id: int, 
    schedule_data: ScheduleCreate
) -> Optional[CalendarEvent]:
    """
    새로운 스케줄을 생성합니다.
    성공 시 생성된 CalendarEvent 객체를, 실패 시 None을 반환합니다.
    """
    try:
        new_schedule = CalendarEvent(
            patient_id=patient_id,
            event_date=schedule_data.date
        )
        
        db.add(new_schedule)
        await db.commit()
        await db.refresh(new_schedule)
        
        return new_schedule
    except Exception:
        await db.rollback()
        return None


async def delete_schedule(db: AsyncSession, patient_id: int) -> str:
    # 1. 삭제할 스케줄을 ID로 조회합니다.
    statement = select(CalendarEvent).where(CalendarEvent.patient_id == patient_id)
    schedule_to_delete = (await db.execute(statement)).scalars().first()

    # 2. 스케줄이 존재하지 않으면 "NOT_FOUND"를 반환합니다.
    if not schedule_to_delete:
        return "NOT_FOUND"

    # 3. 요청자(로그인한 사용자)가 스케줄의 소유자가 아니면 "FORBIDDEN"을 반환합니다.
    if schedule_to_delete.patient_id != patient_id:
        return "FORBIDDEN"
    
    # 4. 모든 검증을 통과하면 DB에서 삭제를 진행하고 "SUCCESS"를 반환합니다.
    await db.delete(schedule_to_delete)
    await db.commit()
    return "SUCCESS"

