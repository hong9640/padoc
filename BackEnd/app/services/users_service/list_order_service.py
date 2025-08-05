# app/services/users_service/list_order_service.py
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models import DoctorPatientViewSetting, Account
from app.exceptions import NotFoundError

async def get_patient_order(db: AsyncSession, doctor_account: Account) -> List[int]:
    """
    의사의 정렬된 환자 목록(connected_patient_order)을 가져옵니다.
    """
    statement = select(DoctorPatientViewSetting).where(DoctorPatientViewSetting.doctor_id == doctor_account.id)
    view_setting = (await db.execute(statement)).scalars().first()

    # 설정이 아직 없으면 빈 리스트를 반환
    if not view_setting:
        return []

    return view_setting.connected_patient_order

async def update_patient_order(
    db: AsyncSession, 
    doctor_account: Account, 
    new_order: List[int]
) -> List[int]:
    """
    의사의 정렬된 환자 목록(connected_patient_order)을 업데이트합니다.
    """
    statement = select(DoctorPatientViewSetting).where(DoctorPatientViewSetting.doctor_id == doctor_account.id)
    view_setting = (await db.execute(statement)).scalars().first()

    if not view_setting:
        # 설정이 없으면 새로 생성
        view_setting = DoctorPatientViewSetting(doctor_id=doctor_account.id)
        db.add(view_setting)
    
    # SQLAlchemy가 변경을 감지하도록 새 리스트를 할당
    view_setting.connected_patient_order = new_order
    
    await db.commit()
    await db.refresh(view_setting)

    return view_setting.connected_patient_order