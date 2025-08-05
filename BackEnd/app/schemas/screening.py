from pydantic import BaseModel, Field
from typing import Union
from app.schemas.features import AhFeatures
from app.models.enums import RecordingTypeEnum


class ScreeningRequest(BaseModel):
    recording_type: RecordingTypeEnum

class SentenceScreeningResult(BaseModel):
    ai_score: int = Field(..., description="ai가 추론한 질환이 있을 가능성(%)", example=20)

class AhScreeningResult(AhFeatures):
    pass

ScreeningResponse = Union[AhFeatures, SentenceScreeningResult]