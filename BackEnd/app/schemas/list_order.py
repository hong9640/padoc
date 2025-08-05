# app/schemas/list_order.py
from typing import List
from pydantic import BaseModel, Field

class PatientOrderPayload(BaseModel):
    patient_order: List[int] = Field(..., example=[3, 1, 5])

class PatientOrderResponse(BaseModel):
    patient_order: List[int]

    class Config:
        from_attributes = True
