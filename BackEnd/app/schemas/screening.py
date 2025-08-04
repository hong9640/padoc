# app/schemas/schema.py

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# enums에서 RecordingTypeEnum을 임포트합니다.
from app.models.enums import RecordingTypeEnum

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

# 스크리닝 응답 스키마
class ScreeningResponse(BaseModel):
    message: str = "음성 진단 결과입니다."
    a_features: Optional[AFeaturesResponse] = None
    sentence_features: Optional[SentenceFeaturesResponse] = None