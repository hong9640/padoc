# app/services/auth_service.py
# 개별 모델 파일에서 필요한 테이블 모델과 스키마를 직접 불러옵니다.

import os, enum
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Depends, status
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional # Optional 임포트 추가
from app.models.accounts import Account
from app.models.patients import Patient, PatientCreate, PatientRead
from app.models.doctors import Doctor, DoctorCreate, DoctorRead
from sqlmodel import select
from sqlalchemy.orm import selectinload
from ..models import Patient, PatientCreate, Doctor, DoctorCreate # DoctorCreate 임포트 확인
from ..db import get_session

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY: raise ValueError("SECRET_KEY not set")
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Role(str, enum.Enum):
    PATIENT = "patient"
    DOCTOR = "doctor"

def get_password_hash(password: str) -> str:
    """
    비밀번호를 해싱합니다.
    """
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    평문 비밀번호와 해싱된 비밀번호를 비교하여 일치하는지 확인합니다.
    """
    return pwd_context.verify(plain_password, hashed_password)

async def check_id_duplication(db: AsyncSession, login_id: str, role: Role):
    """
    로그인 ID의 중복 여부를 확인합니다.
    """
    if role == Role.PATIENT:
        statement = select(Patient).where(Patient.account_id == login_id)
    else: # role == Role.DOCTOR
        statement = select(Doctor).where(Doctor.account_id == login_id)
    
    result = await db.execute(statement)
    if result.scalars().first():
        raise HTTPException(status_code=409, detail="Login ID already registered")

async def register_patient(db: AsyncSession, user_data: PatientCreate) -> PatientRead:
    # 1. Account 객체 생성
    new_account = Account(
        login_id=user_data.login_id,
        password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        email=user_data.email,
        phone_number=user_data.phone_number,
        role="patient"  # User_Role.PATIENT 사용을 권장
    )

    # 2. Patient 객체 생성 및 Account와 연결
    new_patient = Patient(
        address=user_data.address,
        gender=user_data.gender,
        age=user_data.age,
        account=new_account
    )
    
    # 3. 한 번에 세션에 추가하고 commit
    db.add(new_patient)
    await db.commit()
    await db.refresh(new_patient)
    await db.refresh(new_account) # new_account 정보도 최신화

    # 4. PatientRead 응답 모델을 직접 만들어서 반환 (가장 중요!)
    return PatientRead(
        account_id=new_patient.account_id,
        address=new_patient.address,
        gender=new_patient.gender,
        age=new_patient.age,
        login_id=new_account.login_id,
        full_name=new_account.full_name,
        email=new_account.email,
        phone_number=new_account.phone_number,
        role=new_account.role
    )

async def register_doctor(db: AsyncSession, doctor_data: DoctorCreate) -> DoctorRead:
    """
    새로운 의사 사용자를 등록하고, DoctorRead 모델 형식으로 반환합니다.
    """
    # 1. Account 객체 생성
    new_account = Account(
        login_id=doctor_data.login_id,
        password=get_password_hash(doctor_data.password),
        full_name=doctor_data.full_name,
        email=doctor_data.email,
        phone_number=doctor_data.phone_number,
        role="doctor"  # 의사 역할로 지정
    )

    # 2. Doctor 객체 생성 및 Account와 연결
    new_doctor = Doctor(
        valid_license_id=doctor_data.valid_license_id,
        address=doctor_data.address,
        gender=doctor_data.gender,
        is_verified=doctor_data.is_verified,
        age=doctor_data.age,
        account=new_account
    )
    
    # 3. 한 번의 트랜잭션으로 두 객체 모두 저장
    db.add(new_doctor)
    await db.commit()

    # 4. DB에 저장된 최신 정보로 객체 새로고침
    await db.refresh(new_doctor)
    await db.refresh(new_account)

    # 5. DoctorRead 응답 모델을 직접 만들어서 반환
    return DoctorRead(
        account_id=new_doctor.account_id,
        valid_license_id=new_doctor.valid_license_id,
        is_verified=new_doctor.is_verified,
        address=new_doctor.address,
        gender=new_doctor.gender,
        age=new_doctor.age,
        login_id=new_account.login_id,
        full_name=new_account.full_name,
        email=new_account.email,
        phone_number=new_account.phone_number,
        role=new_account.role
    )

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    JWT 액세스 토큰을 생성합니다. (만료 시간 없음)
    경고: 토큰 만료 시간을 지정하지 않으면 보안에 심각한 취약점이 발생할 수 있습니다.
    팀 결정에 따라 'exp' 클레임을 추가하지 않습니다.
    """
    to_encode = data.copy()
    # 팀 결정에 따라 'exp' (expiration time) 클레임을 추가하지 않음
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def authenticate_user(db: AsyncSession, login_id: str, password: str, role: Role):
    """
    로그인 ID와 비밀번호를 사용하여 사용자(환자 또는 의사)를 인증합니다.
    성공 시 해당 객체, 실패 시 None을 반환합니다.
    """
    if role == Role.USER:
        statement = select(Patient).where(Patient.user_id == login_id)
        result = await db.execute(statement)
        user = result.scalars().first()
        if not user or not verify_password(password, user.password):
            return None
        return user
    elif role == Role.DOCTOR:
        statement = select(Doctor).where(Doctor.doctor_login_id == login_id)
        result = await db.execute(statement)
        doctor = result.scalars().first()
        if not doctor or not verify_password(password, doctor.password):
            return None
        return doctor
    return None

# --- JWT 토큰 기반 인증 및 권한 확인을 위한 함수들 ---

from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/sessions")

# get_current_user 및 get_current_doctor 함수는 이전과 동일하게 유지됩니다.
# (라우터에서 직접 사용되지 않아도, get_current_active_entity_info에서
# JWT 페이로드 추출 시 내부적으로 유사한 로직을 사용합니다.)
async def get_current_user(db: AsyncSession = Depends(get_session), token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        user_role: str = payload.get("role")
        if user_id is None or user_role != Role.USER:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    statement = select(Patient).where(Patient.user_id == user_id)
    result = await db.execute(statement)
    user = result.scalars().first()
    if user is None:
        raise credentials_exception
    return user

async def get_current_doctor(db: AsyncSession = Depends(get_session), token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        doctor_login_id: str = payload.get("sub")
        user_role: str = payload.get("role")
        if doctor_login_id is None or user_role != Role.DOCTOR:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    statement = select(Doctor).where(Doctor.doctor_login_id == doctor_login_id)
    result = await db.execute(statement)
    doctor = result.scalars().first()
    if doctor is None:
        raise credentials_exception
    return doctor


async def get_current_active_entity_info(
    db: AsyncSession = Depends(get_session), token: str = Depends(oauth2_scheme)
) -> dict:
    """
    현재 활성화된 사용자(환자 또는 의사)의 ID와 역할을 반환합니다.
    JWT 토큰을 디코딩하고 해당 주체의 정보를 조회합니다.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="자격 증명을 확인할 수 없습니다.", # 한글 메시지로 변경
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        entity_id: str = payload.get("sub")
        entity_role_str: str = payload.get("role")
        if entity_id is None or entity_role_str is None:
            raise credentials_exception
        
        # 문자열 역할을 Role Enum으로 변환
        entity_role = Role(entity_role_str)

    except JWTError:
        raise credentials_exception
    except ValueError: # Enum 변환 실패 시 (예: 알 수 없는 역할)
        raise credentials_exception

    if entity_role == Role.USER:
        statement = select(Patient).where(Patient.user_id == entity_id)
        result = await db.execute(statement)
        entity = result.scalars().first()
    elif entity_role == Role.DOCTOR:
        statement = select(Doctor).where(Doctor.doctor_login_id == entity_id)
        result = await db.execute(statement)
        entity = result.scalars().first()
    else:
        raise credentials_exception # 예상치 못한 역할

    if entity is None:
        raise credentials_exception
    
    # entity_object는 실제 Patient 또는 Doctor 모델 인스턴스입니다.
    return {"id": entity_id, "role": entity_role, "entity_object": entity}

async def verify_password_for_entity(db: AsyncSession, entity_id: str, role: Role, password: str) -> bool:
    """
    주어진 ID와 역할에 해당하는 주체(환자 또는 의사)의 비밀번호가 일치하는지 확인합니다.
    """
    if role == Role.USER:
        statement = select(Patient).where(Patient.user_id == entity_id)
        result = await db.execute(statement)
        entity = result.scalars().first()
        if not entity:
            return False
        return verify_password(password, entity.password)
    elif role == Role.DOCTOR:
        statement = select(Doctor).where(Doctor.doctor_login_id == entity_id)
        result = await db.execute(statement)
        entity = result.scalars().first()
        if not entity:
            return False
        return verify_password(password, entity.password)
    return False


async def request_license_verification(db: AsyncSession, doctor_login_id: str, license_id: str):
    """
    의사 면허 인증 요청을 처리합니다.
    (요청이 성공적으로 접수되면 is_verified를 True로 설정합니다.)
    """
    statement = select(Doctor).where(Doctor.doctor_login_id == doctor_login_id)
    result = await db.execute(statement)
    doctor = result.scalars().first()
    if not doctor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="의사를 찾을 수 없습니다.")
    
    doctor.valid_license_id = license_id
    doctor.is_verified = True # 'OK' 사인에 맞춰 True로 설정
    
    db.add(doctor)
    await db.commit()
    await db.refresh(doctor)
    
    return {"message": "의사 면허 인증 요청이 성공적으로 처리되었습니다."}