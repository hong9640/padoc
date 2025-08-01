# app/services/auth_service.py
# 개별 모델 파일에서 필요한 테이블 모델과 스키마를 직접 불러옵니다.

import os
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Depends, status
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Union
from app.models.accounts import Account
from app.models.patients import Patient, PatientCreate, PatientRead
from app.models.doctors import Doctor, DoctorCreate, DoctorRead
from sqlmodel import select
from sqlalchemy.orm import selectinload
from ..models import Patient, PatientCreate, Doctor, DoctorCreate # DoctorCreate 임포트 확인
from ..db import get_session
from app.schemas.profile import UpdateProfileRequest
from app.models.enums import UserRoleEnum
from sqlalchemy.exc import IntegrityError

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY: raise ValueError("SECRET_KEY not set")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 # 토큰 만료 시간 (예: 30분)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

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

async def is_id_duplicate(db: AsyncSession, login_id: str) -> bool:
    """
    모든 사용자를 대상으로 로그인 ID의 중복 여부를 확인합니다.
    """
    # 1. accounts 테이블에서 login_id로 사용자가 있는지 조회합니다.
    statement = select(Account).where(Account.login_id == login_id)
    existing_account = (await db.execute(statement)).scalars().first()

    # 2. 만약 사용자가 존재한다면, True를 반환합니다.
    if existing_account:
        return True
    else:
        return False

async def register_patient(db: AsyncSession, patient_data: PatientCreate) -> PatientRead | None:
    # 1. Account 객체 생성
    new_account = Account(
        login_id=patient_data.login_id,
        password=get_password_hash(patient_data.password),
        full_name=patient_data.full_name,
        email=patient_data.email,
        phone_number=patient_data.phone_number,
        role="patient"  # User_Role.PATIENT 사용을 권장
    )

    # 2. Patient 객체 생성 및 Account와 연결
    new_patient = Patient(
        address=patient_data.address,
        gender=patient_data.gender,
        age=patient_data.age,
        account=new_account
    )
    
    # 3. 한 번에 세션에 추가하고 commit
    db.add(new_patient)
    try:
        await db.commit()
        await db.refresh(new_patient)
        await db.refresh(new_account)
    except IntegrityError:
        # DB의 UNIQUE 제약 조건 위반 시 (ID 중복 등)
        await db.rollback() # 트랜잭션을 롤백합니다.
        return None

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

async def register_doctor(db: AsyncSession, doctor_data: DoctorCreate) -> DoctorRead | None:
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
        is_verified=False,
        age=doctor_data.age,
        account=new_account
    )
    
    # 3. 한 번의 트랜잭션으로 두 객체 모두 저장
    db.add(new_doctor)
    try:
        await db.commit()
        await db.refresh(new_doctor)
        await db.refresh(new_account)
    except IntegrityError:
        # DB의 UNIQUE 제약 조건 위반 시 (ID 중복 등) 500 에러 대신
        await db.rollback() # 트랜잭션을 롤백합니다.
        return None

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
    JWT 액세스 토큰을 생성합니다.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def authenticate_user(db: AsyncSession, login_id: str, password: str) -> Account | None:
    """
    로그인 ID, 비밀번호, 역할을 사용하여 사용자를 인증합니다.
    성공 시 Account 객체, 실패 시 None을 반환합니다.
    """
    # 1. accounts 테이블에서 login_id로 사용자를 찾습니다.
    statement = select(Account).where(Account.login_id == login_id)
    result = await db.execute(statement)
    account = result.scalars().first()


    # 2. 사용자가 없거나, 비밀번호가 틀리거나, 역할(role)이 다르면 실패 처리
    if not account:
        return None
    if not verify_password(password, account.password):
        return None
    # if account.role != role:
    #     return None
        
    # 3. 모든 인증을 통과하면 account 객체를 반환합니다.
    return account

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
        if user_id is None or user_role != UserRoleEnum.USER:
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
        if doctor_login_id is None or user_role != UserRoleEnum.DOCTOR:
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
    JWT 토큰을 검증하여 현재 로그인된 사용자의 상세 정보(Patient/Doctor 객체)를 반환합니다.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="자격 증명을 확인할 수 없습니다.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 1. 토큰을 디코딩하고 사용자 ID (sub)를 추출합니다.
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        account_id = int(payload.get("sub"))
    except (JWTError, ValueError, TypeError, KeyError):
        # 토큰이 유효하지 않으면 401 에러를 발생시킵니다.
        raise credentials_exception

    # 2. DB에서 account_id로 Account 객체를 조회합니다.
    #    selectinload를 사용하여 연관된 Patient/Doctor 정보를 한 번의 추가 쿼리로 미리 로드합니다.
    statement = (
        select(Account)
        .where(Account.id == account_id)
        .options(selectinload(Account.patient), selectinload(Account.doctor))
    )
    account = (await db.execute(statement)).scalars().first()
    
    # DB에 해당 계정이 없으면 401 에러를 발생시킵니다.
    if account is None:
        raise credentials_exception

    # 3. Account의 역할(role)에 따라 실제 프로필 객체(entity)를 할당합니다.
    entity = None
    if account.role == UserRoleEnum.PATIENT:
        entity = account.patient
    elif account.role == UserRoleEnum.DOCTOR:
        entity = account.doctor

    # 4. [가장 중요한 예외 처리]
    # Account 정보는 있지만, 연결된 Patient/Doctor 정보가 없는 데이터 불일치 상황을 방지합니다.
    # 이 코드가 없으면 라우터에서 404 에러가 발생합니다.
    if entity is None:
        raise credentials_exception
    
    # 5. 모든 검증을 통과하면, 라우터에서 사용할 수 있도록 id와 프로필 객체를 반환합니다.
    return {"id": account.id, "entity_object": entity}

async def verify_password_for_entity(db: AsyncSession, entity_id: int, password: str) -> bool:
    """
    주어진 ID에 해당하는 사용자의 비밀번호가 일치하는지 확인합니다.
    """
    # 1. accounts 테이블에서 고유 ID(PK)로 사용자를 찾습니다.
    account = await db.get(Account, entity_id)

    # 2. 사용자가 없거나 비밀번호가 틀리면 False를 반환합니다.
    if not account:
        return False
    
    if not verify_password(password, account.password):
        return False
        
    # 3. 모든 인증을 통과하면 True를 반환합니다.
    return True


async def request_license_verification(db: AsyncSession, valid_license_id: str) -> bool:
    """
    의사 면허 번호로 의사를 찾아 인증 상태(is_verified)를 True로 변경합니다.
    성공 시 True, 의사를 찾지 못하면 False를 반환합니다.
    """
    # 1. 면허 번호로 의사 정보를 조회합니다.
    statement = select(Doctor).where(Doctor.valid_license_id == valid_license_id)
    doctor = (await db.execute(statement)).scalars().first()

    # 2. 해당 면허 번호를 가진 의사가 없으면 False를 반환합니다.
    if not doctor:
        return False

    # 3. 의사의 인증 상태를 True로 변경하고 DB에 저장합니다.
    doctor.is_verified = True
    db.add(doctor)
    await db.commit()
    
    # 4. 성공적으로 처리되었음을 알리기 위해 True를 반환합니다.
    return True
