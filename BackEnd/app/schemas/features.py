from pydantic import BaseModel
from typing import Optional, List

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

class AhFeatures(BaseModel):
    """'아' 발음 음향 분석 데이터"""
    jitter: JitterMetrics
    shimmer: ShimmerMetrics
    hnr: float
    nhr: float
    f0: float
    max_f0: float
    min_f0: float

class SampledDataPoint(BaseModel):
    energy: float
    frequency: float

class VoiceSamplingData(BaseModel):
    sampling_rate: int
    data_points: List[SampledDataPoint]

class SentenceFeatures(BaseModel):
    """문장 발음 분석 데이터"""
    cpp: float
    csid: float
    sampling_data: Optional[VoiceSamplingData] = None

class ParkinsonPredictionResult(BaseModel):
    """파킨슨병 진단 결과"""
    ai_score: float
    diagnosis: str
    
