# app/services/dashboard_service.py

from datetime import date, timedelta
from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.models.voice_records import VoiceRecord
from app.models.advanced_training_informations import AdvancedTrainingInformation
from app.schemas.dashboard import AdvTrainingInformationList, VoiceInformationList



async def get_patient_training_history(
    self,
    db: AsyncSession,
    patient_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> AdvTrainingInformationList:
    """
    특정 환자의 심화 훈련 기록을 기간에 따라 조회합니다.
    라우터의 /dashboard/patient 엔드포인트에서 사용됩니다.

    Args:
        db (AsyncSession): 데이터베이스 세션.
        patient_id (int): 조회할 환자의 ID (account_id).
        start_date (Optional[date]): 조회 시작일.
        end_date (Optional[date]): 조회 종료일.

    Returns:
        List[AdvancedTrainingInformation]: 조회된 심화 훈련 기록 리스트.
    """
    # 1. 기본 쿼리문 작성
    statement = select(AdvancedTrainingInformation).where(
        AdvancedTrainingInformation.patient_id == patient_id
    )

    # 2. 기간 필터링 조건 추가
    if start_date:
        statement = statement.where(AdvancedTrainingInformation.created_at >= start_date)
    if end_date:
        # end_date는 해당 날짜의 23:59:59까지 포함하도록 설정
        statement = statement.where(
            AdvancedTrainingInformation.created_at < end_date + timedelta(days=1)
        )

    # 3. 최신순으로 정렬
    statement = statement.order_by(AdvancedTrainingInformation.created_at.desc())

    # 4. 쿼리 실행 및 결과 반환
    result = await db.execute(statement)
    return list(result.scalars().all())

async def get_patient_voice_records(
    self,
    db: AsyncSession,
    patient_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> VoiceInformationList:
    """
    의사가 특정 환자의 음성 기록 및 분석 데이터를 기간에 따라 조회합니다.
    라우터의 /dashboard/doctor/{patient_id} 엔드포인트에서 사용됩니다.

    Args:
        db (AsyncSession): 데이터베이스 세션.
        patient_id (int): 조회할 환자의 ID (account_id).
        start_date (Optional[date]): 조회 시작일.
        end_date (Optional[date]): 조회 종료일.

    Returns:
        List[VoiceRecord]: 음성 기록 및 관련 분석 데이터가 포함된 리스트.
    """
    # 1. 기본 쿼리문 작성
    # voice_records를 조회하면서 연관된 a_features와 sentence_features를 함께 로드(eager loading)합니다.
    # 이를 통해 N+1 쿼리 문제를 방지하여 성능을 개선합니다.
    statement = (
        select(VoiceRecord)
        .options(
            selectinload(VoiceRecord.a_features),
            selectinload(VoiceRecord.sentence_features),
        )
        .where(VoiceRecord.patient_id == patient_id)
    )

    # 2. 기간 필터링 조건 추가
    if start_date:
        statement = statement.where(VoiceRecord.created_at >= start_date)
    if end_date:
        # end_date는 해당 날짜의 23:59:59까지 포함하도록 설정
        statement = statement.where(
            VoiceRecord.created_at < end_date + timedelta(days=1)
        )

    # 3. 최신순으로 정렬
    statement = statement.order_by(VoiceRecord.created_at.desc())

    # 4. 쿼리 실행 및 결과 반환
    result = await db.execute(statement)
    return list(result.scalars().all())
