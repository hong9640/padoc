# app/routers/users/profile.py
from datetime import datetime
from typing import Union

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas.base import ErrorResponse
from app.schemas.profile import (DoctorWithAccountId, PatientWithAccountId,
                                 UpdateProfileRequest)
from app.services import auth_service
from app.services.users_service import profile_service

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
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info)
):
    """
    서비스를 호출하여 프로필 정보를 가져오고, 결과가 없으면 커스텀 에러를 반환합니다.
    """
    entity_object = current_user_data.get("entity_object")
    
    # 서비스 호출
    profile = await profile_service.get_profile(entity_object=entity_object)

    # 라우터에서 결과 확인 및 에러 처리
    if not profile:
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
    
    return profile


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
    current_user_data: dict = Depends(auth_service.get_current_active_entity_info)
):
    """
    서비스를 호출하여 프로필을 수정하고, 결과가 없으면 커스텀 에러를 반환합니다.
    """
    entity_object = current_user_data.get("entity_object")
    
    # 서비스 호출
    updated_profile = await profile_service.update_profile(
        db=db,
        entity_object=entity_object,
        update_data=payload
    )

    # 라우터에서 결과 확인 및 에러 처리
    if not updated_profile:
        error_content = ErrorResponse(
            timestamp=datetime.now(),
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error="Internal Server Error",
            message="프로필 정보를 업데이트하는 중 오류가 발생했습니다."
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_content.model_dump(mode='json')
        )
        
    return updated_profile
