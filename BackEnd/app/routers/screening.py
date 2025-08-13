from fastapi import APIRouter, Depends, UploadFile, File, Form
from app.models.enums import RecordingTypeEnum
from voice_analysis_server.service.voice_data_proc_service import process_voice_for_screening
from app.schemas.screening import ScreeningResponse
from app.schemas.base import ErrorResponse
from app.exceptions import BackEndInternalError


router = APIRouter(
    prefix="/screening",
    tags=["screening"]
)

@router.post(
    "",
    response_model=ScreeningResponse,
    responses={
        400: {"model": ErrorResponse, "description": "잘못된 요청(ex: 잘못된 파일 형식, 빈 파일 등)"},
        500: {"model": ErrorResponse, "description": "서버 내부 오류"},
    },
)
async def analyze_voice(
    voice_file: UploadFile = File(..., description="분석할 음성 wav 파일"),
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

    return analysis_result
