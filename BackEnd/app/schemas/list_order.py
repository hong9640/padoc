# /schemas/view_settings.py
from typing import List
from pydantic import BaseModel, Field

class ViewSettingsUpdate(BaseModel):
    connected_patient_order: List[int] = Field(..., example=[3, 1, 5])


class PatientOrderPayload(BaseModel):
    connected_patient_order: List[int] = Field(..., alias="patient_order")
    class Config:
        orm_mode = True
        allow_population_by_field_name = True