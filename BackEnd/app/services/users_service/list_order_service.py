# app/services/users_service/list_order_service.py
import logging
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models import DoctorPatientViewSetting, Account, PatientDoctorAccess
from app.models.enums import ConnectionStatusEnum, UserRoleEnum
from app.exceptions import NotFoundError, PermissionDeniedError
from app.schemas.list_order import PatientOrder
from app.services.users_service.connection_service import get_connection_list


async def _init_patient_order(db: AsyncSession, doctor_id: int) -> PatientOrder:
    """의사의 환자 목록 순서를 최초로 생성하고 저장합니다.

    현재 연결된 환자 목록을 기반으로 기본 순서를 생성하여 DB에 저장한 후,
    생성된 순서 정보를 반환합니다.

    Args:
        db: 데이터베이스 세션입니다.
        doctor_id: 순서를 초기화할 의사의 계정 ID입니다.

    Returns:
        새롭게 생성되고 저장된 PatientOrder 스키마 객체를 반환합니다.
    """
    connection_list = await get_connection_list(db, doctor_id, UserRoleEnum.DOCTOR)
    ret = PatientOrder(patient_order=[connection.patient_id for connection in connection_list])

    view_setting_stmt = select(DoctorPatientViewSetting).where(
        DoctorPatientViewSetting.doctor_id == doctor_id
    )
    view_setting = (await db.execute(view_setting_stmt)).scalars().first()

    if not view_setting:
        view_setting = DoctorPatientViewSetting(doctor_id=doctor_id)
        db.add(view_setting)
    
    view_setting.connected_patient_order = ret.patient_order

    await db.commit()
    return ret
    

async def get_patient_order(db: AsyncSession, doctor_id: int) -> PatientOrder:
    """의사의 정렬된 환자 목록 순서를 조회합니다.

    만약 저장된 순서 정보가 없다면, 현재 연결된 환자 목록을 기반으로
    기본 순서를 생성하고 저장한 뒤 그 결과를 반환합니다.

    Args:
        db: 데이터베이스 세션입니다.
        doctor_id: 환자 목록 순서를 조회할 의사의 계정 ID입니다.

    Returns:
        저장되어 있거나 새로 생성된 PatientOrder 스키마 객체를 반환합니다.
    """
    statement = select(DoctorPatientViewSetting).where(
        DoctorPatientViewSetting.doctor_id == doctor_id
    )
    view_setting = (await db.execute(statement)).scalars().first()

    if not view_setting or not view_setting.connected_patient_order:
        return await _init_patient_order(db, doctor_id)

    return PatientOrder(patient_order=view_setting.connected_patient_order)


async def update_patient_order(
    db: AsyncSession, doctor_id: int, new_order: List[int]
) -> None:
    """의사의 환자 목록 순서(connected_patient_order)를 업데이트합니다.

    제공된 새로운 순서(new_order)가 현재 의사와 'APPROVED' 상태인
    환자 목록 전체와 정확히 일치하는지 검증 후 업데이트를 수행합니다.

    Args:
        db: 데이터베이스 세션입니다.
        doctor_id: 순서를 업데이트할 의사의 계정 ID입니다.
        new_order: 새롭게 정렬된 환자 계정 ID의 리스트입니다.

    Raises:
        PermissionDeniedError: new_order 리스트가 실제 승인된 환자 목록과 일치하지 않을 경우 발생합니다.
        
    Returns:
        None
    """
    # 1. 의사와 연결된 'APPROVED' 상태의 모든 환자 ID를 조회합니다.
    approved_patients_stmt = (
        select(PatientDoctorAccess.patient_id)
        .where(PatientDoctorAccess.doctor_id == doctor_id)
        .where(PatientDoctorAccess.connection_status == ConnectionStatusEnum.APPROVED)
    )
    approved_patient_ids = (await db.execute(approved_patients_stmt)).scalars().all()
    
    # 2. new_order의 모든 patient_id가 approved_patient_ids에 포함되어 있는지 확인합니다.
    if set(new_order) != set(approved_patient_ids):
        logging.error(f"환자 목록 불일치: 요청된 목록={new_order}, 승인된 목록={approved_patient_ids}")
        raise PermissionDeniedError("제공된 환자 목록이 실제 승인된 환자 목록과 일치하지 않습니다.")

    # 3. DoctorPatientViewSetting을 조회하거나 새로 생성합니다.
    view_setting_stmt = select(DoctorPatientViewSetting).where(
        DoctorPatientViewSetting.doctor_id == doctor_id
    )
    view_setting = (await db.execute(view_setting_stmt)).scalars().first()

    if not view_setting:
        view_setting = DoctorPatientViewSetting(doctor_id=doctor_id)
        db.add(view_setting)

    # 4. 순서를 업데이트하고 커밋합니다.
    view_setting.connected_patient_order = new_order

    await db.commit()
    await db.refresh(view_setting)