from fastapi import APIRouter, Depends, Path, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Union, List
from datetime import datetime

from app.db import get_session
from app.services import auth_service, dashboard_service
from app.schemas.dashboard import (
    AdvTrainingInformationList as PatientDashboardResponse,
    VoiceInformationList as DoctorDashboardResponse
)

from app.schemas.base import ErrorResponse
from app.models.enums import UserRoleEnum
from app.models.patients import Patient
from app.models.doctors import Doctor

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
)

@router.get(
    "/patient",
    response_model=PatientDashboardResponse,
    summary="환자/보호자용 대시보드 전체 데이터 조회",
    responses={
        404: {"model": ErrorResponse, "description": "환자 정보를 찾을 수 없음"},
        403: {"model": ErrorResponse, "description": "권한 없음"}
    }
)
async def get_patient_dashboard(
    db: AsyncSession = Depends(get_session),
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info)
):
    """
    환자/보호자가 자신의 대시보드 정보를 조회합니다.
    """
    account_id = current_user_data.get("id")
    entity_object = current_user_data.get("entity_object")

    training_history = await dashboard_service.get_patient_training_history(db, account_id)

    return PatientDashboardResponse(
        trainings=training_history
    )


@router.get(
    "/doctor/{patient_id}",
    response_model=DoctorDashboardResponse,
    summary="의사용 특정 환자 상세 데이터 조회",
    responses={
        404: {"model": ErrorResponse, "description": "환자 정보를 찾을 수 없음"},
        403: {"model": ErrorResponse, "description": "권한 없음"}
    }
)
async def get_patient_details_for_doctor(
    patient_id: int = Path(..., title="환자 ID"),
    db: AsyncSession = Depends(get_session),
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info)
):
    """
    의사가 특정 환자의 상세 대시보드 정보를 조회합니다.
    """
    entity_object = current_user_data.get("entity_object")

    if not isinstance(entity_object, Doctor):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="의사만 환자의 대시보드를 조회할 수 있습니다."
        )
    
    # TODO: 의사와 환자 간의 연결 관계 확인 로직 추가 필요

    patient_voices = await dashboard_service.get_patient_voice_records(db, patient_id)
    
    if not patient_voices:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="해당 환자의 음성 기록을 찾을 수 없습니다."
        )

    return DoctorDashboardResponse(
        voices=patient_voices
    )