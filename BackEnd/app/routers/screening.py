# app/routers/screening.py

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlmodel import Session
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

# --- 의존성 및 모델 임포트 ---
from app.db import get_session # 프로젝트의 DB 세션 의존성에 맞게 수정하세요.
from app.models.voice_records import VoiceRecord, recording_type
from app.services.screening_service import screening_service, ScreeningService


# =================================================================
# API 응답 스키마 (Pydantic Models)
# =================================================================

class JitterFeatures(BaseModel):
    local: Optional[float] = None
    rap: Optional[float] = None
    ppq5: Optional[float] = None
    ddp: Optional[float] = None

class ShimmerFeatures(BaseModel):
    local: Optional[float] = None
    apq3: Optional[float] = None
    apq5: Optional[float] = None
    apq11: Optional[float] = None
    dda: Optional[float] = None

class AFeaturesResponse(BaseModel):
    jitter: JitterFeatures = Field(default_factory=JitterFeatures)
    shimmer: ShimmerFeatures = Field(default_factory=ShimmerFeatures)
    hnr: Optional[float] = None
    nhr: Optional[float] = None
    f0: Optional[float] = None
    max_f0: Optional[float] = None
    min_f0: Optional[float] = None

class DataPoint(BaseModel):
    energy: Optional[float] = None
    frequency: Optional[float] = None

class SamplingData(BaseModel):
    sampling_rate: Optional[int] = None
    data_points: Optional[List[DataPoint]] = None

class SentenceFeaturesResponse(BaseModel):
    cpp: Optional[float] = None
    csid: Optional[float] = None
    sampling_data: Optional[SamplingData] = None

class ScreeningResponse(BaseModel):
    id: int
    patient_id: int
    related_voice_record_id: Optional[int] = None
    file_path: str
    recording_type: recording_type
    a_features: Optional[AFeaturesResponse] = None
    sentence_features: Optional[SentenceFeaturesResponse] = None
    created_at: datetime

    class Config:
        from_attributes = True


# =================================================================
# 라우터 및 엔드포인트
# =================================================================

router = APIRouter()

def _build_response(record: VoiceRecord) -> ScreeningResponse:
    """DB 모델 객체를 API 응답 스키마로 변환합니다."""
    a_features_response = None
    if record.a_features:
        a_features_response = AFeaturesResponse(
            jitter=JitterFeatures(local=record.a_features.jitter_local, rap=record.a_features.jitter_rap, ppq5=record.a_features.jitter_ppq5, ddp=record.a_features.jitter_ddp),
            shimmer=ShimmerFeatures(local=record.a_features.shimmer_local, apq3=record.a_features.shimmer_apq3, apq5=record.a_features.shimmer_apq5, apq11=record.a_features.shimmer_apq11, dda=record.a_features.shimmer_dda),
            hnr=record.a_features.hnr, nhr=record.a_features.nhr, f0=record.a_features.f0, max_f0=record.a_features.max_f0, min_f0=record.a_features.min_f0
        )

    sentence_features_response = None
    if record.sentence_features and record.sentence_features.sampling_data:
        sentence_features_response = SentenceFeaturesResponse(
            cpp=record.sentence_features.cpp,
            csid=record.sentence_features.csid,
            sampling_data=SamplingData(**record.sentence_features.sampling_data)
        )

    return ScreeningResponse(
        id=record.id,
        patient_id=record.patient_id,
        related_voice_record_id=record.related_voice_record_id,
        file_path=record.file_path,
        recording_type=record.type,
        created_at=record.created_at,
        a_features=a_features_response,
        sentence_features=sentence_features_response
    )

@router.post("/screening", response_model=ScreeningResponse)
def run_screening(
    db: Session = Depends(get_session),
    service: ScreeningService = Depends(lambda: screening_service),
    patient_id: int = Form(...),
    type: recording_type = Form(..., alias="recording_type"),
    related_voice_record_id: Optional[int] = Form(None),
    voice_file: UploadFile = File(...)
):
    """음성 파일을 업로드하여 스크리닝을 진행하고 분석 결과를 반환합니다."""
    if not voice_file.content_type.startswith("audio/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file type. Please upload an audio file.")

    # 1. 서비스 레이어를 호출하여 DB 작업을 수행하고, 결과(DB 객체)를 받습니다.
    voice_record_db = service.create_screening_record(
        db=db,
        patient_id=patient_id,
        voice_file=voice_file,
        type=type,
        related_voice_record_id=related_voice_record_id
    )
    
    # 2. DB 객체를 클라이언트에게 보낼 최종 응답 스키마로 변환하여 반환합니다.
    return _build_response(voice_record_db)
