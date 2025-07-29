# app/services/auth_service.py
# 개별 모델 파일에서 필요한 테이블 모델과 스키마를 직접 불러옵니다.

import os, enum
from fastapi import HTTPException
from jose import jwt
from passlib.context import CryptContext
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import User, UserCreate 
from ..models import Doctor       

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY: raise ValueError("SECRET_KEY not set")
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Role(str, enum.Enum):
    USER = "user"; DOCTOR = "doctor"

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

async def check_id_duplication(db: AsyncSession, login_id: str, role: Role):
    if role == Role.USER:
        statement = select(User).where(User.user_id == login_id)
    else:
        statement = select(Doctor).where(Doctor.doctor_login_id == login_id)
    
    result = await db.execute(statement)
    if result.scalars().first():
        raise HTTPException(status_code=409, detail="Login ID already registered")

async def register_patient(db: AsyncSession, user_data: UserCreate) -> User:
    hashed_password = get_password_hash(user_data.password)
    db_user = User.model_validate(user_data)
    db_user.password = hashed_password
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user