from pydantic import BaseModel, Field
from typing import Union
from enum import Enum
from app.schemas.features import AhFeatures


class RecordingType(str, Enum):
    NONE = "None"
    VOICE_A = "voice_a"
    VOICE_SENTENCE = "voice_sentence"


class ScreeningRequest(BaseModel):
    recording_type: RecordingType


class SentenceScreeningResult(BaseModel):
    ai_score: int = Field(..., description="ai가 추론한 질환이 있을 가능성(%)", example=20)

class AhScreeningResult(AhFeatures):
    pass


ScreeningResponse = Union[AhScreeningResult, SentenceScreeningResult]