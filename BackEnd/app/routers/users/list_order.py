from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas.base import ErrorResponse, SuccessResponse
from app.schemas.list_order import PatientOrderPayload
from app.services import auth_service
from app.services.users_service import list_order_service
from app.models import Account
from app.models.enums import UserRoleEnum
from app.exceptions import PermissionDeniedError, NotFoundError


router = APIRouter(prefix="/list-order", tags=["list-order"])


@router.get(
    "/",
    response_model=PatientOrderPayload,
    status_code=status.HTTP_200_OK,
    summary="의사의 환자 목록 순서 조회",
    responses={404: {"model": ErrorResponse, "description": "정보를 찾을 수 없음"}},
)
async def get_my_list(
    db: AsyncSession = Depends(get_session),
    session_info: dict = Depends(auth_service.get_current_active_session_info),
):
    """
    로그인된 의사의 환자 목록 순서를 조회합니다.
    - **doctor** 역할만 이 엔드포인트를 사용할 수 있습니다.
    """
    account_id = session_info.get("account_id")
    role = session_info.get("role")

    if role != UserRoleEnum.DOCTOR:
        raise PermissionDeniedError("의사만 접근 가능합니다.")

    doctor_account = await db.get(Account, int(account_id))
    if not doctor_account:
        raise NotFoundError("의사 정보를 찾을 수 없습니다.")

    patient_order = await list_order_service.get_patient_order(db, doctor_account)
    return PatientOrderPayload(patient_order=patient_order)


@router.post(
    "/",
    response_model=SuccessResponse,
    summary="의사의 환자 목록 순서 수정",
    responses={
        400: {"model": ErrorResponse, "description": "잘못된 요청"},
        404: {"model": ErrorResponse, "description": "정보를 찾을 수 없음"},
        500: {"model": ErrorResponse, "description": "업데이트 실패"},
    },
)
async def update_my_list(
    payload: PatientOrderPayload,
    db: AsyncSession = Depends(get_session),
    session_info: dict = Depends(auth_service.get_current_active_session_info),
):
    """
    로그인된 의사의 환자 목록 순서를 수정합니다.
    - **doctor** 역할만 이 엔드포인트를 사용할 수 있습니다.
    """
    account_id = session_info.get("account_id")
    role = session_info.get("role")

    if role != UserRoleEnum.DOCTOR:
        raise PermissionDeniedError("의사만 접근 가능합니다.")

    doctor_account = await db.get(Account, int(account_id))
    if not doctor_account:
        raise NotFoundError("의사 정보를 찾을 수 없습니다.")

    await list_order_service.update_patient_order(
        db, doctor_account, payload.patient_order
    )
    return SuccessResponse(message="환자 목록 순서가 성공적으로 업데이트되었습니다.")