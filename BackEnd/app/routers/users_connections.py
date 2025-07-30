from fastapi import APIRouter, Depends, Path, Body
from pydantic import BaseModel, Field
from typing import List, Dict

# TODO: 실제 사용자 인증을 위한 의존성(dependency) 함수로 교체해야 합니다.
# 예: from ..dependencies import get_current_user

router = APIRouter(
    prefix="/users/connections",
    tags=["Patient Connections (사용자 연결)"],
)

# --- Pydantic 모델 (Request Bodies) ---

class ConnectionRequestSchema(BaseModel):
    """데이터 열람 요청 시 사용되는 스키마"""
    patient_username: str = Field(..., description="데이터 열람을 요청할 환자의 아이디", example="patient123")

class ApproveRequestSchema(BaseModel):
    """데이터 열람 요청 승인 시 사용되는 스키마"""
    request_id: int = Field(..., description="승인할 요청의 고유 ID", example=1)


# --- API 엔드포인트 ---

@router.put("/request", summary="(의사용) 환자에게 데이터 열람 요청")
async def request_connection(
    request_data: ConnectionRequestSchema,
    current_user: dict = Depends(lambda: {})
) -> Dict[str, str]:
    """의사가 환자의 아이디(username)로 데이터 열람 권한을 요청합니다."""
    # TODO: 데이터 열람 요청 로직 구현
    return {"message": "Connection request sent successfully."}

@router.get("/requests", summary="(환자용) 받은 데이터 열람 요청 목록 조회")
async def get_connection_requests(current_user: dict = Depends(lambda: {})) -> List[Dict]:
    """환자에게 온 승인/거절하지 않은 데이터 열람 요청 목록을 조회합니다."""
    # TODO: 받은 데이터 열람 요청 목록 조회 로직 구현
    return [{"request_id": 1, "doctor_name": "김의사", "request_date": "2024-05-21"}]

@router.post("/approve", summary="(환자용) 데이터 열람 요청 승인")
async def approve_connection(
    approval_data: ApproveRequestSchema,
    current_user: dict = Depends(lambda: {})
) -> Dict[str, str]:
    """환자가 request_id에 해당하는 요청을 승인합니다."""
    # TODO: 데이터 열람 요청 승인 로직 구현
    return {"message": "Connection request approved successfully."}

@router.delete("/{connection_id}", summary="데이터 열람 연결 해제")
async def delete_connection(
    connection_id: int = Path(..., description="해제할 연결의 고유 ID", example=123),
    current_user: dict = Depends(lambda: {})
) -> Dict[str, str]:
    """connection_id에 해당하는 의사-환자 연결을 해제합니다."""
    # TODO: 데이터 열람 연결 해제 로직 구현
    return {"message": "Connection deleted successfully."}