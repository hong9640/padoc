# app/services/users_service/connection_service.py
"""의사-환자 연결 관련 서비스 로직"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models.patient_doctor_access import PatientDoctorAccess, ConnectionStatusEnum


async def check_connection(db: AsyncSession, doctor_id: int, patient_id: int) -> bool:
    """의사와 환자 간에 승인된(APPROVED) 연결이 존재하는지 확인합니다.

    Args:
        db: 데이터베이스 세션입니다.
        doctor_id: 의사의 계정 ID (account_id) 입니다.
        patient_id: 환자의 계정 ID (account_id) 입니다.

    Returns:
        승인된 연결이 존재하면 True, 그렇지 않으면 False를 반환합니다.
    """
    statement = (
        select(PatientDoctorAccess)
        .where(PatientDoctorAccess.doctor_id == doctor_id)
        .where(PatientDoctorAccess.patient_id == patient_id)
        .where(PatientDoctorAccess.status == ConnectionStatusEnum.APPROVED)
    )

    connection = (await db.execute(statement)).first()

    return connection is not None
