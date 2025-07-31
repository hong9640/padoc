# app/schemas/base.py
from datetime import date, datetime
from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ConnectionRequestPayload(BaseModel):
    patient_id: int

class ApproveConnectionRequest(BaseModel):
    request_id: int
