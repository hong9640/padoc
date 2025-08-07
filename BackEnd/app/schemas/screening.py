from pydantic import BaseModel, ConfigDict, Field
from typing import Union
from app.schemas.features import AFeature, ParkinsonPredictionResult
from app.models.enums import RecordingTypeEnum


class ScreeningRequest(BaseModel):
    recording_type: RecordingTypeEnum

class SentenceScreeningResult(ParkinsonPredictionResult):
    model_config = ConfigDict(from_attributes=True)

class AhScreeningResult(AFeature):
    model_config = ConfigDict(from_attributes=True)

ScreeningResponse = Union[AhScreeningResult, SentenceScreeningResult]