from typing import List
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from app.db import get_session
from app.schemas.base import ErrorResponse
from app.schemas.schedule import ScheduleDate, ScheduleListResponse, ScheduleCreate, PermissionDeniedError, ScheduleNotFoundError
from app.schemas.base import SuccessResponse
from app.services import auth_service
from app.services.users_service import schedules_service
from app.models.enums import UserRoleEnum
from app.models import Account
from app.schemas.list_order import PatientOrderPayload

router = APIRouter(prefix="/list-order", tags=["list-order"])

@router.get(
    "/",
    response_model=PatientOrderPayload,
    status_code=status.HTTP_200_OK,
    # API 문서에 커스텀 에러 응답을 명시합니다.
    responses={404: {"model": ErrorResponse, "description": "정보를 찾을 수 없읍"}},
)
async def get_my_list(
    db: AsyncSession = Depends(get_session),
    session_info: dict = Depends(auth_service.get_current_active_session_info),
):
   pass


@router.post(
    "/",
    response_model=SuccessResponse,
    summary="내 프로필 정보 수정",
    responses={500: {"model": ErrorResponse, "description": "프로필 업데이트 실패"}},
)
async def update_my_list(
    db: AsyncSession = Depends(get_session),
):
    pass