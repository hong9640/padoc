# app/routers/screening_router.py

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from typing import Optional
from app.models.enums import RecordingTypeEnum
from app.services.screening_service import ScreeningService
from app.services.auth_service import get_current_active_session_info
from app.schemas.screening import ScreeningResponse, AFeaturesResponse, SentenceFeaturesResponse
from app.models.accounts import Account
from app.schemas.base import ErrorResponse
from app.exceptions import BackEndInternalError


router = APIRouter(
    prefix="/screening",
    tags=["screening"]
)

@router.post(
        "/", 
        response_model=ScreeningResponse,
        responses={
        409: {"model": ErrorResponse, "description": "ID가 중복될 경우"},
        500: {"model": ErrorResponse, "description": "서버 내부 오류로 인한 실패"},
    },
        )
async def analyze_and_diagnose(
    voice_file: UploadFile = File(..., description="분석을 위한 훈련 음성 파일 (wav, mp3 등)"),
    # 파일이 아닌 숫자를 보낸다.(Form)
    patient_id: int = Form(..., description="음성 파일 소유 환자 ID"),
    recording_type: RecordingTypeEnum = Form(..., description="'a' 소리 또는 문장 소리"),
    current_user: Account = Depends(get_current_active_session_info)
):
    """
    음성 파일을 받아 AI 모델로 진단하고, 그 결과를 반환합니다.
    """
    if current_user.id != patient_id:
        raise PermissionError()

    # 스크리닝 서비스 호출
    analysis_result = await ScreeningService.process_voice_for_screening(
        voice_file=voice_file,
        voice_type=recording_type
    )

    # 응답 스키마에 맞게 결과를 정리
    if isinstance(analysis_result, AFeaturesResponse):
        return ScreeningResponse(
            id=1, # DB 저장이 없으므로 임시 ID
            patient_id=patient_id,
            file_path=voice_file.filename,
            recording_type=recording_type,
            a_features=analysis_result
        )
    elif isinstance(analysis_result, SentenceFeaturesResponse):
        return ScreeningResponse(
            id=1, # DB 저장이 없으므로 임시 ID
            patient_id=patient_id,
            file_path=voice_file.filename,
            recording_type=recording_type,
            sentence_features=analysis_result
        )
    else:
        raise BackEndInternalError(message="알 수 없는 분석 결과 형식입니다.")