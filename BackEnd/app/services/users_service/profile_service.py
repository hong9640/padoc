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
from app.models import Patient, PatientCreate, Doctor, DoctorCreate # DoctorCreate 임포트 확인
from app.db import get_session
from app.schemas.profile import UpdateProfileRequest
from app.models.enums import UserRoleEnum
from sqlalchemy.exc import IntegrityError
from app.schemas.profile import PatientWithAccountId, DoctorWithAccountId

async def get_profile(
    entity_object: Optional[Union[Patient, Doctor]]
) -> Optional[Union[Patient, Doctor]]:
    """
    인증 과정에서 조회된 사용자 프로필 객체를 반환합니다.
    만약 객체가 없다면 None을 반환합니다.
    """
    # 서비스는 전달받은 객체의 유효성만 확인하고 그대로 반환합니다.
    if not entity_object:
        return None
    return entity_object

async def update_profile(
    db: AsyncSession,
    entity_object: Union[Patient, Doctor],
    update_data: UpdateProfileRequest
) -> Optional[Union[Patient, Doctor]]:
    """
    사용자의 프로필 정보를 수정하고, 성공 시 업데이트된 객체를, 실패 시 None을 반환합니다.
    """
    # 1. entity_object에 연결된 Account 객체를 가져옵니다.
    account = entity_object.account
    if not account:
        # 계정 정보를 찾을 수 없으면 None을 반환하여 실패를 알립니다.
        return None

    # 2. 업데이트할 데이터를 사전(dict) 형태로 변환합니다.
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

    return entity_object