# app/schemas/connection.py
from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict

from app.models.enums import ConnectionStatusEnum


class ConnectionRequestPayload(BaseModel):
    patient_id: int

class ApproveConnectionRequest(BaseModel):
    request_id: int

class Connection(BaseModel):
    """의사-환자 간 데이터 열람 연결 정보 (patient_doctor_access 테이블)"""
    id: int
    doctor_id: int
    patient_id: int
    status: ConnectionStatusEnum = ConnectionStatusEnum.PENDING
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "doctor_id": 2,
                "patient_id": 101,
                "status": "pending",
                "created_at": "2024-05-20T10:00:00Z",
                "updated_at": "2024-05-20T10:05:00Z",
            }
        }
    )

class ConnectionList(BaseModel):
    """연결 정보 목록"""
    connections: List[Connection]

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "connections": [
                    {
                        "id": 1,
                        "doctor_id": 2,
                        "patient_id": 101,
                        "status": "approved",
                        "created_at": "2024-05-20T10:00:00Z",
                        "updated_at": "2024-05-20T10:05:00Z",
                    },
                    {
                        "id": 2,
                        "doctor_id": 2,
                        "patient_id": 102,
                        "status": "pending",
                        "created_at": "2024-05-21T11:00:00Z",
                        "updated_at": "2024-05-21T11:00:00Z",
                    }
                ]
            }
        }
    )
