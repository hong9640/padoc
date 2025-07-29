# app/routers/auth.py
# 개별 모델 파일에서 필요한 스키마를 직접 불러옵니다.

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..services import auth_service
from ..models import UserCreate, UserRead
from ..db import get_session

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/patients", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def signup_patient(payload: UserCreate, db: AsyncSession = Depends(get_session)):
    await auth_service.check_id_duplication(db, login_id=payload.user_id, role=auth_service.Role.USER)
    new_user = await auth_service.register_patient(db=db, user_data=payload)
    return new_user