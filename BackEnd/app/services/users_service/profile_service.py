import os
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Depends, status
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Union
from app.models.accounts import Account
from app.models.patients import Patient, PatientCreate, PatientRead
from app.models.doctors import Doctor, DoctorCreate, DoctorRead
from sqlmodel import select
from sqlalchemy.orm import selectinload
from app.models import (
    Patient,
    PatientCreate,
    Doctor,
    DoctorCreate,
)  # DoctorCreate 임포트 확인
from app.db import get_session
from app.schemas.profile import UpdateProfileRequest
from app.models.enums import UserRoleEnum
from sqlalchemy.exc import IntegrityError
from app.schemas.profile import PatientWithAccountId, DoctorWithAccountId
from app.exceptions import BackEndInternalError


async def get_profile(
    db: AsyncSession, account_id: int, role: UserRoleEnum
) -> Optional[Union[PatientWithAccountId, DoctorWithAccountId]]:
    """
    사용자 id를 통해 프로필 정보를 조회합니다.
    """
    if role == UserRoleEnum.PATIENT:
        statement = (
            select(Account, Patient)
            .join(Patient, Account.id == Patient.account_id)
            .where(Patient.account_id == account_id)
            .options(selectinload(Patient.account))
        )
    elif role == UserRoleEnum.DOCTOR:
        statement = (
            select(Account, Doctor)
            .join(Doctor, Account.id == Doctor.account_id)
            .where(Doctor.account_id == account_id)
            .options(selectinload(Doctor.account))
        )
    else:
        raise BackEndInternalError("잘못된 역할이 입력되었습니다.")

    account_data, patient_data = (await db.execute(statement)).first()

    # 두 객체의 데이터를 합쳐서 완전한 profile_data를 만듦
    full_profile_data = {**account_data.model_dump(), **patient_data.model_dump()}

    if role == UserRoleEnum.DOCTOR:
        return DoctorWithAccountId(**full_profile_data)
    elif role == UserRoleEnum.PATIENT:
        return PatientWithAccountId(**full_profile_data)


async def update_profile(
    db: AsyncSession,
    account_id: int,
    role: UserRoleEnum,
    update_data: UpdateProfileRequest,
):
    """
    사용자의 프로필 정보를 수정하고, 성공 시 업데이트된 객체를, 실패 시 None을 반환합니다.
    """
    # Fetch the existing profile based on role and account_id
    if role == UserRoleEnum.PATIENT:
        statement = (
            select(Patient)
            .where(Patient.account_id == account_id)
            .options(selectinload(Patient.account))
        )
    elif role == UserRoleEnum.DOCTOR:
        statement = (
            select(Doctor)
            .where(Doctor.account_id == account_id)
            .options(selectinload(Doctor.account))
        )
    else:
        raise BackEndInternalError("잘못된 역할이 입력되었습니다.")

    entity_object = (await db.execute(statement)).scalars().first()

    if not entity_object:
        return None  # Profile not found

    # 1. entity_object에 연결된 Account 객체를 가져옵니다.
    account = entity_object.account
    if not account:
        # 계정 정보를 찾을 수 없으면 None을 반환하여 실패를 알립니다.
        return None

    # 2. 업데이트할 데이터를 사전(dict) 형태로 변환합니다.
    # update_data는 UpdateProfileRequest 타입이므로, model_dump를 사용합니다.
    update_dict = update_data.model_dump(exclude_unset=True)

    # 3. 공통 정보(Account)와 역할별 정보(Patient/Doctor)를 순회하며 업데이트합니다.
    for key, value in update_dict.items():
        if hasattr(account, key):
            setattr(account, key, value)
        elif hasattr(entity_object, key):
            setattr(entity_object, key, value)

    # 4. 변경된 내용을 세션에 추가하고 DB에 커밋합니다.
    db.add(account)
    db.add(entity_object)
    await db.commit()

    # 5. DB의 최신 정보로 객체를 갱신합니다.
    await db.refresh(account)
    await db.refresh(entity_object)
