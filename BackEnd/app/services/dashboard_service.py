# app/services/dashboard_service.py

from datetime import date
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.models.voice_records import VoiceRecord
from app.models.advanced_training_informations import AdvancedTrainingInformation


async def get_patient_training_history(
    db: AsyncSession,
    patient_id: int,
    start_date: date,
    end_date: date,
) -> List[AdvancedTrainingInformation]:
    """
    특정 환자의 심화 훈련 기록을 기간에 따라 조회합니다.

    Args:
        db: 데이터베이스 세션입니다.
        patient_id: 조회할 환자의 ID (account_id)입니다.
        start_date: 조회 시작일입니다.
        end_date: 조회 종료일입니다.

    Returns:
        조회된 심화 훈련 기록(AdvancedTrainingInformation)의 리스트입니다.
    """
    statement = (
        select(AdvancedTrainingInformation)
        .where(AdvancedTrainingInformation.patient_id == patient_id)
        .where(AdvancedTrainingInformation.created_at.between(start_date, end_date))
        .order_by(AdvancedTrainingInformation.created_at.desc())
    )

    result = await db.execute(statement)
    return list(result.scalars().all())


async def get_patient_voice_records(
    db: AsyncSession,
    patient_id: int,
    start_date: date,
    end_date: date,
) -> List[VoiceRecord]:
    """
    의사가 특정 환자의 음성 기록 및 분석 데이터를 기간에 따라 조회합니다.

    Args:
        db: 데이터베이스 세션입니다.
        patient_id: 조회할 환자의 ID (account_id)입니다.
        start_date: 조회 시작일입니다.
        end_date: 조회 종료일입니다.

    Returns:
        음성 기록(VoiceRecord) 및 관련 분석 데이터가 포함된 리스트입니다.
    """
    statement = (
        select(VoiceRecord)
        .options(
            selectinload(VoiceRecord.a_features),
            selectinload(VoiceRecord.sentence_features),
        )
        .where(VoiceRecord.patient_id == patient_id)
        .where(VoiceRecord.created_at.between(start_date, end_date))
        .order_by(VoiceRecord.created_at.desc())
    )

    result = await db.execute(statement)
    return list(result.scalars().all())