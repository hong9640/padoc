# app/routers/users/connections.py
from datetime import datetime
from typing import List, Union

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas.base import ErrorResponse
from app.schemas.connection import (
    ApproveConnectionRequest,
    Connection,
    ConnectionList,
    ConnectionRequestPayload,
)
from app.services import auth_service
from app.services.users_service import connections_service, profile_service

router = APIRouter(
    prefix="/connections",
    tags=["connections"],
)


@router.get(
    "/",
    response_model=ConnectionList,
    summary="연결된/대기 중인 사용자 목록 조회",
    responses={500: {"model": ErrorResponse, "description": "연결 목록 조회 실패"}},
)
async def get_connections(
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info),
    db: AsyncSession = Depends(get_session),
):
    """
    현재 로그인된 사용자(환자 또는 의사)의 연결된 또는 대기 중인 사용자 목록을 조회합니다.
    """
    # 1. 세션 정보를 바탕으로 유저 정보 파싱하여 accout_id와 role 확인
    account_id = current_user_data.get("account_id")
    role = current_user_data.get("role")

    try:
        # 2. 해당 세션 정보를 통해 db에서 연결 또는 대기 중인 사용자 목록 조회
        connections = await connections_service.get_connections_by_user(
            db, account_id=account_id, role=role
        )
        # 3. DB 데이터를 응답 형식에 맞춰 전송
        return {"connections": connections}
    except Exception as e:
        # 예외: 기타 시스템 에러
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"시스템 에러: {e}",
        )


@router.post(
    "/requests",
    response_model=Connection,
    summary="의사가 환자에게 연결 요청",
    responses={
        403: {"model": ErrorResponse, "description": "권한 없음"},
        409: {"model": ErrorResponse, "description": "이미 연결된 환자"},
        500: {"model": ErrorResponse, "description": "연결 요청 실패"},
    },
)
async def request_connection(
    payload: ConnectionRequestPayload,
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info),
    db: AsyncSession = Depends(get_session),
):
    """
    의사가 환자에게 데이터 열람 연결을 요청합니다.
    """
    # 1. 세션 정보를 바탕으로 유저 정보 파싱하여 accout_id와 role 확인
    doctor_id = current_user_data.get("account_id")
    role = current_user_data.get("role")

    # 예외: 환자 계정에서 이 api를 호출한 경우
    if role != auth_service.Role.DOCTOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="의사만 연결 요청을 보낼 수 있습니다."
        )

    try:
        # 2. 요청한 환자 id와 연결하는 튜플 생성 및 등록
        new_connection = await connections_service.create_connection_request(
            db, doctor_id=doctor_id, patient_id=payload.patient_id
        )
        # 3. 등록 성공 여부를 응답 형식에 맞춰 전송
        return new_connection
    except connections_service.AlreadyConnectedError as e:
        # 예외: 이미 연결된 경우
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        # 예외: 기타 시스템 에러
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"시스템 에러: {e}",
        )


@router.put(
    "/approve",
    response_model=Connection,
    summary="환자가 의사의 연결 요청을 승인",
    responses={
        403: {"model": ErrorResponse, "description": "권한 없음"},
        404: {"model": ErrorResponse, "description": "요청을 찾을 수 없음"},
        409: {"model": ErrorResponse, "description": "잘못된 요청 상태"},
        500: {"model": ErrorResponse, "description": "연결 승인 실패"},
    },
)
async def approve_connection(
    payload: ApproveConnectionRequest,
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info),
    db: AsyncSession = Depends(get_session),
):
    """
    환자가 의사의 데이터 열람 연결 요청을 승인합니다.
    """
    # 1. 세션 정보를 바탕으로 유저 정보 파싱하여 accout_id와 role 확인
    patient_id = current_user_data.get("account_id")
    role = current_user_data.get("role")

    # 예외: 의사 계정에서 요청한 경우
    if role != auth_service.Role.USER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="환자만 연결을 승인할 수 있습니다."
        )

    try:
        # 2. 요청한 환자 id와 연결된 튜플 조회 및 상태 변경
        updated_connection = await connections_service.approve_connection_request(
            db, request_id=payload.request_id, patient_id=patient_id
        )
        # 3. 연결 성공 여부를 응답 형식에 맞춰 전송
        return updated_connection
    except connections_service.ConnectionRequestNotFoundError as e:
        # 예외: 요청 자체가 존재하지 않는 경우
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except connections_service.InvalidConnectionStatusError as e:
        # 예외: 튜플 상태가 대기 중이 아닌 경우
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        # 예외: 기타 시스템 에러
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"시스템 에러: {e}",
        )


@router.delete(
    "/{connection_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="의사-환자 연결 끊기",
    responses={
        404: {"model": ErrorResponse, "description": "연결을 찾을 수 없음"},
        409: {"model": ErrorResponse, "description": "잘못된 연결 상태"},
        500: {"model": ErrorResponse, "description": "연결 끊기 실패"},
    },
)
async def disconnect_connection(
    connection_id: int,
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info),
    db: AsyncSession = Depends(get_session),
):
    """
    의사 또는 환자가 데이터 열람 연결을 끊습니다.
    """
    # 1. 세션 정보를 바탕으로 유저 정보 파싱하여 accout_id와 role 확인
    account_id = current_user_data.get("account_id")
    role = current_user_data.get("role")

    try:
        # 2. 요청한 환자 id와 연결된 튜플 조회 및 상태 변경
        await connections_service.disconnect(
            db, connection_id=connection_id, requester_id=account_id, requester_role=role
        )
        # 3. 연결 성공 여부를 응답 형식에 맞춰 전송 (204 No Content)
        return
    except connections_service.ConnectionNotFoundError as e:
        # 예외: 요청 자체가 존재하지 않는 경우
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except connections_service.InvalidConnectionStatusError as e:
        # 예외: 튜플 상태가 연결 중이 아닌 경우
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        # 예외: 기타 시스템 에러
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"시스템 에러: {e}",
        )