# app/routers/users/profile.py
from datetime import datetime
from typing import Union

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas.base import ErrorResponse
from app.schemas.profile import (DoctorWithAccountId, PatientWithAccountId, UpdateProfileRequest)
from app.services import auth_service
from app.services.users_service import profile_service
from app.models import Patient, Doctor
from app.models.enums import UserRoleEnum

router = APIRouter(
    prefix="/profile",
    tags=["profile"],
)

@router.get(
    "/",
    response_model=Union[PatientWithAccountId, DoctorWithAccountId],
    status_code=status.HTTP_200_OK,
    # API 문서에 커스텀 에러 응답을 명시합니다.
    responses={
        404: {"model": ErrorResponse, "description": "사용자를 찾을 수 없음"}
    }
)
async def get_my_profile(
    current_user_data: dict = Depends(auth_service.get_current_active_session_info)
):
    """
    서비스를 호출하여 프로필 정보를 가져오고, 결과가 없으면 커스텀 에러를 반환합니다.
    """
    entity_object = current_user_data.get("entity_object")

    # 라우터에서 결과 확인 및 에러 처리
    if not entity_object:
        error_content = ErrorResponse(
            timestamp=datetime.now(),
            status=status.HTTP_404_NOT_FOUND,
            error="Not Found",
            message="요청한 사용자의 프로필을 찾을 수 없습니다."
        )
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=error_content.model_dump(mode='json')
        )
    
    # 받은 patient나 doctor 정보를 json 형태로 변환
    entity_data = entity_object.model_dump()
    # 위에서 받은 데이터의 account의 정보를 json 형태로 변환
    account_data = entity_object.account.model_dump()

    # 2. 두 딕셔너리를 결합하여 하나의 평평한 딕셔너리로 만듭니다.
    combined_data = {**account_data, **entity_data}

    # 3. 역할(role)에 따라 적절한 Pydantic 모델을 사용하여 응답 객체를 생성합니다.
    if entity_object.account.role == UserRoleEnum.PATIENT:
        response_data = PatientWithAccountId(**combined_data)
    else: # DOCTOR 인 경우
        response_data = DoctorWithAccountId(**combined_data)

    return response_data


@router.put(
    "/",
    response_model=Union[PatientWithAccountId, DoctorWithAccountId],
    summary="내 프로필 정보 수정",
    responses={
        500: {"model": ErrorResponse, "description": "프로필 업데이트 실패"}
    }
)
async def update_my_profile(
    payload: UpdateProfileRequest,
    db: AsyncSession = Depends(get_session),
    current_user_data: dict = Depends(auth_service.get_current_active_session_info)
):
    entity_object = current_user_data.get("entity_object")
    
    # 서비스 호출
    updated_profile = await profile_service.update_profile(
        db=db,
        entity_object=entity_object,
        update_data=payload
    )

    if not updated_profile:
        # ... (기존 에러 처리 로직) ...
        # 이 부분은 수정할 필요 없습니다.
        pass

    # --- GET 라우터에서 사용했던 해결책을 그대로 적용 ---

    # 1. 업데이트된 ORM 객체와 중첩된 account 객체를 딕셔너리로 변환
    entity_data = updated_profile.model_dump()
    account_data = updated_profile.account.model_dump()

    # 2. 두 딕셔너리를 결합하여 하나의 평평한 딕셔너리로 만듦
    combined_data = {**account_data, **entity_data}

    # 3. 역할에 따라 적절한 Pydantic 모델로 변환
    if updated_profile.account.role == UserRoleEnum.PATIENT:
        response_data = PatientWithAccountId(**combined_data)
    else: # DOCTOR
        response_data = DoctorWithAccountId(**combined_data)

    return response_data
