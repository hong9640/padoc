# app/services/users_service/list_order_service.py
import logging
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models import DoctorPatientViewSetting, Account, PatientDoctorAccess
from app.models.enums import ConnectionStatusEnum
from app.exceptions import NotFoundError, PermissionDeniedError


async def get_patient_order(db: AsyncSession, doctor_account: Account) -> List[int]:
    """
    의사의 정렬된 환자 목록(connected_patient_order)을 가져옵니다.
    """
    statement = select(DoctorPatientViewSetting).where(
        DoctorPatientViewSetting.doctor_id == doctor_account.id
    )
    view_setting = (await db.execute(statement)).scalars().first()

    # 설정이 아직 없으면 빈 리스트를 반환
    if not view_setting:
        return []

    return view_setting.connected_patient_order


async def update_patient_order(
    db: AsyncSession, doctor_account: Account, new_order: List[int]
) -> List[int]:
    """
    의사의 정렬된 환자 목록(connected_patient_order)을 업데이트합니다.
    - `new_order`의 모든 환자는 의사와 `APPROVED` 상태여야 합니다.
    """
    # 1. 의사와 연결된 'APPROVED' 상태의 모든 환자 ID를 조회합니다.
    approved_patients_stmt = (
        select(PatientDoctorAccess.id)
        .where(PatientDoctorAccess.doctor_id == doctor_account.id)
        .where(PatientDoctorAccess.connection_status == ConnectionStatusEnum.APPROVED)
    )
    approved_patient_ids = (await db.execute(approved_patients_stmt)).scalars().all()
    
    # 2. new_order의 모든 patient_id가 approved_patient_ids에 포함되어 있는지 확인합니다.
    if set(new_order) != set(approved_patient_ids):
        logging.error(f"환자 목록 불일치: 요청된 목록={new_order}, 승인된 목록={approved_patient_ids}")
        raise PermissionDeniedError("제공된 환자 목록이 승인된 환자 목록과 일치하지 않습니다.")

    # 3. DoctorPatientViewSetting을 조회하거나 새로 생성합니다.
    view_setting_stmt = select(DoctorPatientViewSetting).where(
        DoctorPatientViewSetting.doctor_id == doctor_account.id
    )
    view_setting = (await db.execute(view_setting_stmt)).scalars().first()

    if not view_setting:
        view_setting = DoctorPatientViewSetting(doctor_id=doctor_account.id)
        db.add(view_setting)

    # 4. 순서를 업데이트하고 커밋합니다.
    view_setting.connected_patient_order = new_order

    await db.commit()
    await db.refresh(view_setting)

    return view_setting.connected_patient_order