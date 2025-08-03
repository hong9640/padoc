# app/routers/users/schedules.py
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas.base import ErrorResponse
from app.schemas.schedule import ScheduleDate, ScheduleListResponse
from app.schemas.base import SuccessResponse
from app.services import auth_service
from app.services.users_service import schedules_service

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
    current_user_data: dict = Depends(auth_service.get_current_active_session_info),
    db: AsyncSession = Depends(get_session),
):
    """
    현재 로그인된 환자의 스케줄 목록을 조회합니다.
    """
    # 1. 세션 정보를 바탕으로 유저 정보 파싱하여 account_id와 role 확인
    account_id = current_user_data.get("account_id")
    role = current_user_data.get("role")

    # 예외: 환자가 아닌 경우
    if role != auth_service.Role.USER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="환자만 스케줄을 조회할 수 있습니다.",
        )

    try:
        # 2. 요청한 환자 id로 작성된 스케줄 튜플 조회
        schedules = await schedules_service.get_schedules_by_patient_id(
            db, patient_id=account_id
        )
        # 3. 스케줄 튜플 리스트를 응답 형식에 맞춰 전송
        return {"schedules": schedules}
    except Exception as e:
        # 예외: 기타 시스템 에러
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"시스템 에러: {e}",
        )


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
    """
    새로운 스케줄을 생성합니다.
    """
    # 1. 세션 정보를 바탕으로 유저 정보 파싱하여 account_id와 role 확인
    account_id = current_user_data.get("account_id")
    role = current_user_data.get("role")

    # 2. 요청한 환자 id와 연결된 튜플 조회 및 상태 변경
    try:
        new_schedule = await schedules_service.create_schedule(
            db, patient_id=account_id, schedule_data=payload
        )
        # 3. 연결 성공 여부를 응답 형식에 맞춰 전송
        return new_schedule
    except schedules_service.ConnectionRequestNotFoundError as e:
        # 예외: 요청 자체가 존재하지 않는 경우
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except schedules_service.InvalidConnectionStatusError as e:
        # 예외: 튜플 상태가 연결 중이 아닌 경우
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        # 예외: 기타 시스템 에러
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"시스템 에러: {e}",
        )


@router.delete(
    "/{schedule_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="스케줄 삭제",
    responses={
        403: {"model": ErrorResponse, "description": "권한 없음"},
        404: {"model": ErrorResponse, "description": "스케줄을 찾을 수 없음"},
        409: {"model": ErrorResponse, "description": "잘못된 스케줄 상태"},
        500: {"model": ErrorResponse, "description": "스케줄 삭제 실패"},
    },
)
async def delete_schedule(
    schedule_id: int,
    current_user_data: dict = Depends(auth_service.get_current_active_session_info),
    db: AsyncSession = Depends(get_session),
):
    """
    스케줄을 삭제합니다.
    """
    # 1. 세션 정보를 바탕으로 유저 정보 파싱하여 account_id와 role 확인
    account_id = current_user_data.get("account_id")
    role = current_user_data.get("role")

    # 2. 요청한 환자 id와 연결된 튜플 조회 및 상태 변경
    try:
        await schedules_service.delete_schedule(
            db, schedule_id=schedule_id, requester_id=account_id, requester_role=role
        )
        # 3. 연결 성공 여부를 응답 형식에 맞춰 전송 (204 No Content)
        return
    except schedules_service.ScheduleNotFoundError as e:
        # 예외: 요청 자체가 존재하지 않는 경우
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except schedules_service.InvalidScheduleStatusError as e:
        # 예외: 튜플 상태가 연결 중이 아닌 경우
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        # 예외: 기타 시스템 에러
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"시스템 에러: {e}",
        )
