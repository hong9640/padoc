# app/routers/users/schedules.py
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


router = APIRouter(
    prefix="/schedules",
    tags=["schedules"],
)

@router.get(
    "/",
    response_model=ScheduleListResponse,
    summary="환자의 스케줄 목록 조회",
    responses={
        403: {"model": ErrorResponse, "description": "권한 없음"},
        500: {"model": ErrorResponse, "description": "스케줄 목록 조회 실패"},
    },
)
async def get_schedules(
<<<<<<< HEAD
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info),
    db: AsyncSession = Depends(get_session)
=======
    current_user_data: dict = Depends(auth_service.get_current_active_session_info),
    db: AsyncSession = Depends(get_session),
>>>>>>> c1e59aaac3fa38010aca76a72835e2db8d50e290
):
    patient_id = current_user_data.get("id")
    entity = current_user_data.get("entity_object")
    
    if entity.account.role != UserRoleEnum.PATIENT:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="환자만 스케줄을 조회할 수 있습니다.")

    # 서비스는 이제 ORM 객체 리스트를 반환합니다. try/except가 필요 없습니다.
    schedules = await schedules_service.get_schedules_by_patient_id(db, patient_id=patient_id)
    return {"appointment_dates": schedules}


@router.post(
    "/",
    response_model=SuccessResponse,
    summary="스케줄 생성",
    responses={
        403: {"model": ErrorResponse, "description": "권한 없음"},
        404: {"model": ErrorResponse, "description": "요청을 찾을 수 없음"},
        409: {"model": ErrorResponse, "description": "잘못된 요청 상태"},
        500: {"model": ErrorResponse, "description": "스케줄 생성 실패"},
    },
)
async def create_schedule(
    payload: ScheduleDate,
    current_user_data: dict = Depends(auth_service.get_current_active_session_info),
    db: AsyncSession = Depends(get_session),
):
    patient_id = current_user_data.get("id")
    entity = current_user_data.get("entity_object")

    if entity.account.role != UserRoleEnum.PATIENT:
       raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="환자만 스케줄을 생성할 수 있습니다."
        )

    new_schedule = await schedules_service.create_schedule(
        db, patient_id=patient_id, schedule_data=payload
    )

    # 서비스단에서 생성에 실패하면 None을 반환하도록 하고, 라우터에서 에러를 처리합니다.
    if not new_schedule:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="스케줄 생성에 실패했습니다.")
        
    return SuccessResponse(message="스케줄이 성공적으로 생성되었습니다.")


@router.delete(
    "/",
    status_code=status.HTTP_200_OK,
    summary="스케줄 삭제",
    response_model=SuccessResponse,
    responses={
        403: {"model": ErrorResponse, "description": "권한 없음"},
        404: {"model": ErrorResponse, "description": "스케줄을 찾을 수 없음"},
        409: {"model": ErrorResponse, "description": "잘못된 스케줄 상태"},
        500: {"model": ErrorResponse, "description": "스케줄 삭제 실패"},
    },
)
async def delete_schedule(
<<<<<<< HEAD
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info),
=======
    schedule_id: int,
    current_user_data: dict = Depends(auth_service.get_current_active_session_info),
>>>>>>> c1e59aaac3fa38010aca76a72835e2db8d50e290
    db: AsyncSession = Depends(get_session),
):
    patient_id = current_user_data.get("id")
    result_status = await schedules_service.delete_schedule(
        db, patient_id=patient_id
    )
    
    if result_status == "NOT_FOUND":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="삭제할 스케줄을 찾을 수 없습니다."
        )
    
    if result_status == "FORBIDDEN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="이 스케줄을 삭제할 권한이 없습니다."
        )
    return SuccessResponse(message="요청이 성공적으로 처리 되었습니다.")