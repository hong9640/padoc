from fastapi import APIRouter, Depends, UploadFile, File, Form
from app.models.enums import RecordingTypeEnum
from app.services.screening_service import process_voice_for_screening
from app.schemas.screening import ScreeningResponse, AFeaturesResponse, SentenceFeaturesResponse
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
        400: {"model": ErrorResponse, "description": "잘못된 요청"},
        500: {"model": ErrorResponse, "description": "서버 내부 오류"},
    },
)
async def analyze_voice(
    voice_file: UploadFile = File(..., description="분석할 음성 파일 (wav)"),
    recording_type: RecordingTypeEnum = Form(..., description="'a' 또는 문장 녹음 유형"),
):
    """
    IoT 기기에서 음성 파일을 받아 AI 모델로 분석하고, 그 결과를 즉시 반환합니다.
    이 엔드포인트는 인증이 필요 없으며, 결과를 데이터베이스에 저장하지 않습니다.
    """
    analysis_result = await process_voice_for_screening(
        voice_file=voice_file,
        voice_type=recording_type,
    )

    response_data = {}

    if isinstance(analysis_result, AFeaturesResponse):
        response_data["a_features"] = analysis_result
    elif isinstance(analysis_result, SentenceFeaturesResponse):
        response_data["sentence_features"] = analysis_result
    else:
        # 서비스에서 이미 처리되었어야 하지만, 안전을 위해 추가
        raise BackEndInternalError("알 수 없는 분석 결과 형식입니다.")

    return ScreeningResponse(**response_data)
