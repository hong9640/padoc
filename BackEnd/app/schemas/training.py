from pydantic import BaseModel, Field
from app.models import enums
from typing import Optional, List, Union



# 훈련 음성 파일 제출 요청 시 받는 데이터
class TrainingBasicUploadRequest(BaseModel):
    file_name: str = Field(..., example="training_voice_20250804.wav")
    device_id: str = Field(..., example="iot-device-12345")
    patient_id: int = Field(..., example=1)
    type: enums.RecordingTypeEnum = Field(..., example="voice_a")

# 백엔드가 클라이언트에 응답할 데이터 (업로드 URL)
class TrainingUploadUrlResponse(BaseModel):
    record_id: int
    upload_url: str

class AdvancedTrainingRequest(BaseModel):
    record_id: int = Field(..., example=1)

class AFeaturesSchema(BaseModel):
    record_id: int
    jitter_local: float
    jitter_rap: float
    jitter_ppq5: float
    jitter_ddp: float
    shimmer_local: float
    shimmer_apq3: float
    shimmer_apq5: float
    shimmer_apq11: float
    shimmer_dda: float
    hnr: float
    nhr: float
    f0: float
    max_f0: float
    min_f0: float


class SentenceFeaturesSchema(BaseModel):
    record_id: int
    cpp: float
    csid: float
    sampling_data: dict

class AdvancedTrainingResultResponse(BaseModel):
    message: str = "심화 훈련 결과가 성공적으로 처리되었습니다."
    record_id: int
    result: Optional[Union[AFeaturesSchema, SentenceFeaturesSchema]] 
