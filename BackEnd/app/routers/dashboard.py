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
    # 1. 세션 정보를 바탕으로 유저 정보 파싱
    account_id = current_user_data.get("id") # noqa
    entity_object = current_user_data.get("entity_object")

    if not isinstance(entity_object, Patient):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="환자 또는 보호자만 접근할 수 있습니다."
        )

    # TODO: 2. DB에서 요청받은 기간에 맞게 기본 훈련 결과(음성에 대한 특징 데이터) 정보 조회
    #       - 기간 파라미터(start_date, end_date)를 쿼리로 받도록 추가해야 합니다.
    #       - 예외 처리: 잘못된 기간 기입 (종료일이 시작일 보다 빠른 경우 등)
    training_history = await dashboard_service.get_patient_training_history(db, account_id)

    # 3. DB 데이터를 응답 형식에 맞춰 전송
    # 예외 처리: 데이터가 존재하지 않음 (서비스 로직에서 빈 리스트를 반환할 수 있으므로, 여기서는 그대로 반환)
    return PatientDashboardResponse(trainings=training_history)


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
    # 1. 세션 정보를 바탕으로 유저 정보 파싱
    entity_object = current_user_data.get("entity_object")

    # 2. 권한 확인: 의사만 접근 가능
    if not isinstance(entity_object, Doctor):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="의사만 환자의 대시보드를 조회할 수 있습니다."
        )
    
    # TODO: 2. 권한 확인: 요청받은 환자와의 연결 확인
    #       - 예외 처리: 환자 접근 권한 없음
    # is_connected = await connection_service.check_connection(db, doctor_id=entity_object.account_id, patient_id=patient_id)
    # if not is_connected:
    #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="해당 환자에 대한 접근 권한이 없습니다.")

    # TODO: 3. DB에서 요청받은 기간에 맞게 기본 훈련 결과(음성에 대한 특징 데이터) 정보 조회
    #       - 기간 파라미터(start_date, end_date)를 쿼리로 받도록 추가해야 합니다.
    #       - 예외 처리: 잘못된 기간 기입 (종료일이 시작일 보다 빠른 경우 등)
    patient_voices = await dashboard_service.get_patient_voice_records(db, patient_id)
    
    # 4. DB 데이터를 응답 형식에 맞춰 전송
    # 예외 처리: 데이터가 존재하지 않음 (서비스 로직에서 빈 리스트를 반환할 수 있으므로, 여기서는 그대로 반환)
    return DoctorDashboardResponse(voices=patient_voices)