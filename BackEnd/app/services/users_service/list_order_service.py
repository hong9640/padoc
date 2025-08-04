
from typing import Optional, Union

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.exceptions import BackEndInternalError
from app.models import (
    Account,
    Doctor,
    Patient,
    DoctorPatientViewSetting
)
from app.models.enums import UserRoleEnum
from app.schemas.profile import DoctorWithAccountId, PatientWithAccountId, UpdateProfileRequest


async def get_list_order(
    db: AsyncSession, account_id: int, role: UserRoleEnum
) -> Optional[DoctorPatientViewSetting]:
    if role == UserRoleEnum.DOCTOR:
        statement = (
            select(Account, Doctor)
            .join(Doctor, Account.id == Doctor.account_id)
            .where(Doctor.account_id == account_id)
        )
    else:
        raise BackEndInternalError("잘못된 역할이 입력되었습니다.")
    
    result = (await db.execute(statement)).first()
    if not result:
        return None

    account_data, specific_profile_data = result

    # 두 객체의 데이터를 합쳐서 완전한 profile_data를 만듦
    full_profile_data = {**account_data.model_dump(), **specific_profile_data.model_dump()}

    if role == UserRoleEnum.DOCTOR:
        return DoctorWithAccountId(**full_profile_data)


async def update_list_order(
    db: AsyncSession,
    account_id: int,
    role: UserRoleEnum,
    update_data: UpdateProfileRequest,
) -> Optional[DoctorPatientViewSetting]:

    # 역할을 기반으로 수정할 프로필 객체를 조회합니다.
    if role == UserRoleEnum.DOCTOR:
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