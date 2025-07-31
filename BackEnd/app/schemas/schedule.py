# app/schemas/base.py
from datetime import date, datetime
from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field

class ScheduleDate(BaseModel):
    schedule_id: int
    patient_id: int
    date: date
    model_config = ConfigDict(from_attributes=True)

class ScheduleListResponse(BaseModel):
    appointment_dates: List[ScheduleDate]