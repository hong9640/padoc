# app/schemas/base.py
from datetime import date, datetime
from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field

class RecordingTypeEnum(str, Enum):
    none = "None"
    voice_a = "voice_a"
    voice_sentence = "voice_sentence"


class JitterMetrics(BaseModel):
    local: float
    rap: float
    ppq5: float
    ddp: float

class ShimmerMetrics(BaseModel):
    local: float
    apq3: float
    apq5: float
    apq11: float
    dda: float

class SampledDataPoint(BaseModel):
    energy: float
    frequency: float

class VoiceSamplingData(BaseModel):
    sampling_rate: int
    data_points: List[SampledDataPoint]

class VoiceAFeatures(BaseModel):
    """'아' 발음 음향 분석 데이터"""
    jitter: JitterMetrics
    shimmer: ShimmerMetrics
    hnr: float
    nhr: float
    f0: float
    max_f0: float
    min_f0: float

class VoiceSentenceFeatures(BaseModel):
    """문장 발음 분석 데이터"""
    cpp: float
    csid: float
    sampling_data: Optional[VoiceSamplingData] = None

class VoiceInformation(BaseModel):
    """음성 분석 정보 통합 스키마"""
    voice_id: int
    patient_id: int
    related_voice_info_id: Optional[int] = None
    file_path: str
    recording_type: RecordingTypeEnum
    a_features: Optional[VoiceAFeatures] = None
    sentence_features: Optional[VoiceSentenceFeatures] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class VoiceInformationList(BaseModel):
    voices: List[VoiceInformation]

class ScreeningRequest(BaseModel):
    file: bytes

class BasicTrainingRequest(BaseModel):
    file: bytes

class AdvTrainingProgressEnum(str, Enum):
    level1 = "level 1"
    level2 = "level 2"
    level3 = "level 3"
    level4 = "level 4"

class AdvTrainingInformation(BaseModel):
    """심화 훈련 결과 정보"""
    avg_score: int
    progress: AdvTrainingProgressEnum
    date: datetime

    model_config = ConfigDict(from_attributes=True)

class AdvTrainingInformationList(BaseModel):
    trainings: List[AdvTrainingInformation]