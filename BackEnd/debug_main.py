# debug_main.py
# 모든 코드를 하나의 파일로 통합한 디버깅용 스크립트

import os
import json
import enum
from contextlib import asynccontextmanager
from datetime import datetime, date, timezone, timedelta # timedelta 추가
from typing import Optional, List, AsyncGenerator
from pydantic import BaseModel, model_validator
import uvicorn
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from jose import jwt, JWTError # JWTError 추가
from passlib.context import CryptContext
from sqlalchemy import Column, ForeignKey, Integer, func, UniqueConstraint
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlmodel import Field, Relationship, SQLModel, select

# ==============================================================================
# 1. 환경 설정 및 DB 연결 (기존 db.py 내용)
# ==============================================================================
print("--- 1. Loading environment and database configuration ---")

# .env 파일 로드
load_dotenv()

# 설정 파일 경로 (이 파일과 같은 위치에 db_access.json이 있어야 합니다)
CONFIG_FILE_PATH = os.path.join(os.path.dirname(__file__), 'db_access.json')

# 설정 파일 읽기
try:
    with open(CONFIG_FILE_PATH, 'r') as f:
        config = json.load(f)
except Exception as e:
    raise RuntimeError(f"App Error: Failed to load or parse db_access.json: {e}")

# 데이터베이스 설정 정보 추출
db_config = config.get("database", {})
DB_HOST = db_config.get("host")
DB_PORT = db_config.get("port")
DB_USERNAME = db_config.get("username")
DB_PASSWORD = db_config.get("password")
DB_NAME = db_config.get("db_name")
DB_SSL_CONFIG = db_config.get("ssl")

if not all([DB_HOST, DB_PORT, DB_USERNAME, DB_PASSWORD, DB_NAME]):
    raise ValueError("App Error: Missing database configuration in db_access.json.")

DATABASE_URL = f"mysql+asyncmy://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    connect_args={"ssl": DB_SSL_CONFIG} if DB_SSL_CONFIG is not None else {}
)

AsyncSessionMaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI 의존성 주입을 위한 비동기 데이터베이스 세션 생성기"""
    async with AsyncSessionMaker() as session:
        yield session

async def create_db_and_tables():
    """SQLModel 메타데이터를 기반으로 모든 테이블을 비동기적으로 생성합니다."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    print("--- Database tables created successfully. ---")


# ==============================================================================
# 2. 모든 모델 정의 (기존 models/ 폴더 내용)
# ==============================================================================
print("--- 2. Defining all SQLModel classes ---")

# --- Enums ---
class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class ConnectionStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    TERMINATED = "terminated"

class VoiceClass(str, enum.Enum):
    NONE = "None"
    VOICE_AH = "voice_ah"
    VOICE_SENTENCE = "voice_sentence"

# --- Base and Schema Models ---

class PatientBase(SQLModel):
    user_id: str = Field(max_length=255, unique=True, index=True)
    full_name: str = Field(max_length=255)
    email: Optional[str] = Field(max_length=255, default=None, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    gender: Optional[Gender] = Field(default=None)
    age: Optional[int] = Field(default=None)

class Patient(PatientBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )

    user_doctor_accesses: List["PatientDoctorAccess"] = Relationship(back_populates="patient_user")
    voice_informations: List["VoiceInformation"] = Relationship(back_populates="patient")
    doctor_notes_received: List["DoctorNote"] = Relationship(back_populates="patient_for_note")
    calendar_events: List["CalendarEvent"] = Relationship(back_populates="patient")

class PatientCreate(PatientBase):
    password: str
    @model_validator(mode='before')
    @classmethod
    def move_phone_to_phone_number(cls, data):
        # 입력 데이터(data)가 딕셔너리이고 'phone' 키를 가지고 있다면,
        if isinstance(data, dict) and 'phone' in data:
            # 'phone' 키의 값을 'phone_number' 키로 옮기고, 기존 'phone' 키는 제거합니다.
            data['phone_number'] = data.pop('phone', None)
        return data

class PatientRead(PatientBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class PatientUpdate(SQLModel):
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None)
    phone_number: Optional[str] = Field(alias='phone', max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    password: Optional[str] = Field(max_length=255, default=None)

class DoctorBase(SQLModel):
    doctor_login_id: str = Field(max_length=255, unique=True, index=True)
    full_name: str = Field(max_length=255)
    valid_license_id: str = Field(max_length=255, unique=True)
    is_verified: bool = Field(default=False)
    email: Optional[str] = Field(max_length=255, default=None, unique=True, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    gender: Optional[Gender] = Field(default=None)
    age: Optional[int] = Field(default=None)

class Doctor(DoctorBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )
    patient_accesses: List["PatientDoctorAccess"] = Relationship(back_populates="doctor_user")
    doctor_notes_written: List["DoctorNote"] = Relationship(back_populates="doctor_for_note")
    user_view_settings: Optional["DoctorPatientViewSetting"] = Relationship(back_populates="doctor_settings")

class DoctorCreate(DoctorBase):
    password: str = Field(max_length=255)

class DoctorRead(DoctorBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class DoctorUpdate(SQLModel):
    doctor_login_id: Optional[str] = Field(max_length=255, default=None, unique=True, index=True)
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None, unique=True, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    password: Optional[str] = Field(max_length=255, default=None)

class PatientDoctorAccessBase(SQLModel):
    patient_id: int
    doctor_id: int
    status: ConnectionStatus = Field(default=ConnectionStatus.PENDING)

class PatientDoctorAccess(PatientDoctorAccessBase, table=True):
    __tablename__ = "user_doctor_access"
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(sa_column=Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True))
    doctor_id: int = Field(sa_column=Column(Integer, ForeignKey("doctor.id", ondelete="CASCADE"), nullable=False, index=True))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )
    __table_args__ = (UniqueConstraint("patient_id", "doctor_id", name="uq_patient_doctor_access"),)
    patient_user: "Patient" = Relationship(back_populates="user_doctor_accesses")
    doctor_user: "Doctor" = Relationship(back_populates="patient_accesses")

class PatientDoctorAccessCreate(PatientDoctorAccessBase):
    pass

class PatientDoctorAccessRead(PatientDoctorAccessBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class PatientDoctorAccessUpdate(SQLModel):
    status: ConnectionStatus

class CalendarEventBase(SQLModel):
    event_date: date
    patient_id: int

class CalendarEvent(CalendarEventBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(sa_column=Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )
    patient: "Patient" = Relationship(back_populates="calendar_events")

class CalendarEventCreate(CalendarEventBase):
    pass

class CalendarEventRead(CalendarEventBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class CalendarEventUpdate(SQLModel):
    event_date: Optional[date] = Field(default=None)

class DoctorNoteBase(SQLModel):
    patient_id: int
    doctor_id: int
    note_content: str

class DoctorNote(DoctorNoteBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(sa_column=Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True))
    doctor_id: int = Field(sa_column=Column(Integer, ForeignKey("doctor.id", ondelete="CASCADE"), nullable=False, index=True))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )
    patient_for_note: "Patient" = Relationship(back_populates="doctor_notes_received")
    doctor_for_note: "Doctor" = Relationship(back_populates="doctor_notes_written")

class DoctorNoteCreate(DoctorNoteBase):
    pass

class DoctorNoteRead(DoctorNoteBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class DoctorNoteUpdate(SQLModel):
    note_content: Optional[str] = Field(default=None)

class DoctorPatientViewSettingBase(SQLModel):
    doctor_id: int
    connected_patient_order: List[int] = Field(default_factory=list)
    pending_patient_order: List[int] = Field(default_factory=list)
    unconnected_patient_order: List[int] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class DoctorPatientViewSetting(DoctorPatientViewSettingBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    doctor_id: int = Field(sa_column=Column(Integer, ForeignKey("doctor.id", ondelete="CASCADE"), unique=True, nullable=False))
    connected_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON))
    pending_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON))
    unconnected_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON))
    updated_at: datetime = Field(sa_column_kwargs={"onupdate": func.now()})
    doctor_settings: "Doctor" = Relationship(back_populates="user_view_settings")

class DoctorPatientViewSettingCreate(DoctorPatientViewSettingBase):
    pass

class DoctorPatientViewSettingRead(DoctorPatientViewSettingBase):
    id: int
    model_config = {"from_attributes": True}

class DoctorPatientViewSettingUpdate(SQLModel):
    connected_patient_order: Optional[List[int]] = Field(default=None)
    pending_patient_order: Optional[List[int]] = Field(default=None)
    unconnected_patient_order: Optional[List[int]] = Field(default=None)

class VoiceInformationBase(SQLModel):
    patient_id: int
    file_path: str = Field(max_length=255)
    status: VoiceClass = Field(default=VoiceClass.NONE)
    jitter_local: Optional[float] = Field(default=None)
    jitter_rap: Optional[float] = Field(default=None)
    jitter_ppq5: Optional[float] = Field(default=None)
    jitter_ddp: Optional[float] = Field(default=None)
    shimmer_local: Optional[float] = Field(default=None)
    shimmer_apq3: Optional[float] = Field(default=None)
    shimmer_apq5: Optional[float] = Field(default=None)
    shimmer_apq11: Optional[float] = Field(default=None)
    shimmer_dda: Optional[float] = Field(default=None)
    hnr: Optional[float] = Field(default=None)
    nhr: Optional[float] = Field(default=None)
    f0: Optional[float] = Field(default=None)
    max_f0: Optional[float] = Field(default=None)
    min_f0: Optional[float] = Field(default=None)
    cpp: Optional[float] = Field(default=None)
    csid: Optional[float] = Field(default=None)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class VoiceInformation(VoiceInformationBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(sa_column=Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True))
    patient: "Patient" = Relationship(back_populates="voice_informations")

class VoiceInformationCreate(SQLModel):
    patient_id: int
    file_path: str
    status: VoiceClass = Field(default=VoiceClass.NONE)

class VoiceInformationRead(VoiceInformationBase):
    id: int
    model_config = {"from_attributes": True}

class VoiceInformationUpdate(SQLModel):
    status: Optional[VoiceClass] = Field(default=None)
    # jitter_local: Optional[float] = Field(default=None) # 제거된 주석, 실제 필드들은 유지되어야 함

# ==============================================================================
# 3. 서비스 로직 정의 (기존 services/auth_service.py 내용)
# ==============================================================================
print("--- 3. Defining service functions ---")

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY: raise ValueError("SECRET_KEY not set")
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Role(str, enum.Enum):
    USER = "user"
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
    if role == Role.USER:
        statement = select(Patient).where(Patient.user_id == login_id)
    else: # role == Role.DOCTOR
        statement = select(Doctor).where(Doctor.doctor_login_id == login_id)
    
    result = await db.execute(statement)
    if result.scalars().first():
        raise HTTPException(status_code=409, detail="Login ID already registered")

# 서비스 계층의 수정된 코드
async def register_patient(db: AsyncSession, user_data: PatientCreate) -> Patient:
    """
    새로운 환자 사용자를 등록합니다.
    """
    hashed_password = get_password_hash(user_data.password)
    # model_validate is preferred over from_orm for pydantic v2+
    db_user = Patient.model_validate(user_data)
    db_user.password = hashed_password
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def register_doctor(db: AsyncSession, doctor_data: DoctorCreate) -> Doctor:
    """
    새로운 의사 사용자를 등록합니다.
    """
    hashed_password = get_password_hash(doctor_data.password)
    db_doctor = Doctor.model_validate(doctor_data)
    db_doctor.password = hashed_password
    db.add(db_doctor)
    await db.commit()
    await db.refresh(db_doctor)
    return db_doctor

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

from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/sessions")

# get_current_user 및 get_current_doctor 함수는 이전과 동일하게 유지됩니다.
# (라우터에서 직접 사용되지 않아도, get_current_active_session_info에서
# JWT 페이로드 추출 시 내부적으로 유사한 로직을 사용합니다.)
async def get_current_user(db: AsyncSession = Depends(get_session), token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("account_id")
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
        doctor_login_id: str = payload.get("account_id")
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

async def get_current_active_session_info(
    db: AsyncSession = Depends(get_session), token: str = Depends(oauth2_scheme)
) -> dict:
    """
    현재 활성화된 사용자(환자 또는 의사)의 ID와 역할을 반환합니다.
    JWT 토큰을 디코딩하고 해당 주체의 정보를 조회합니다.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="자격 증명을 확인할 수 없습니다.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        entity_id: str = payload.get("account_id")
        entity_role_str: str = payload.get("role")
        if entity_id is None or entity_role_str is None:
            raise credentials_exception
        
        entity_role = Role(entity_role_str)

    except JWTError:
        raise credentials_exception
    except ValueError:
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
        raise credentials_exception

    if entity is None:
        raise credentials_exception
    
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
    doctor.is_verified = True
    
    db.add(doctor)
    await db.commit()
    await db.refresh(doctor)
    
    return {"message": "의사 면허 인증 요청이 성공적으로 처리되었습니다."}


# ==============================================================================
# 4. FastAPI 앱 및 라우터 설정 (기존 main.py, routers/auth.py 내용)
# ==============================================================================
print("--- 4. Setting up FastAPI app and routers ---")

# API 요청/응답 데이터 유효성 검사용 Pydantic 스키마 정의
# 이 스키마들은 데이터베이스 모델이 아닌, API 통신을 위한 데이터 형식을 정의하고 유효성을 검사합니다.

class LoginRequest(BaseModel):
    """로그인 요청 시 사용자의 ID, 비밀번호, 역할을 받는 스키마."""
    login_id: str
    password: str
    role: Role # services.auth_service.Role 대신 직접 Role 사용

class Token(BaseModel):
    """로그인 성공 시 반환할 JWT 토큰 정보를 담는 스키마."""
    access_token: str
    token_type: str = "bearer"

class CheckIdDuplicateRequest(BaseModel):
    """아이디 중복 확인 요청 시 ID와 역할을 받는 스키마."""
    login_id: str
    role: Role # services.auth_service.Role 대신 직접 Role 사용

class VerifyPasswordRequest(BaseModel):
    """비밀번호 재확인 요청 시 비밀번호를 받는 스키마."""
    password: str

class DoctorLicenseVerificationRequest(BaseModel):
    """의사 면허 인증 요청 시 의사 로그인 ID와 면허 ID를 받는 스키마."""
    doctor_login_id: str
    license_id: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 시작과 종료 시 처리할 로직"""
    print("--- FastAPI app startup: creating DB tables... ---")
    await create_db_and_tables()
    # 모든 모델 클래스가 정의된 후에 관계를 재설정합니다.
    print("--- Rebuilding model relationships... ---")
    Patient.model_rebuild()
    Doctor.model_rebuild()
    CalendarEvent.model_rebuild()
    DoctorNote.model_rebuild()
    DoctorPatientViewSetting.model_rebuild()
    PatientDoctorAccess.model_rebuild()
    VoiceInformation.model_rebuild()
    print("--- Model relationships rebuilt successfully. ---")
    yield
    print("--- FastAPI app shutdown. ---")

app = FastAPI(lifespan=lifespan)

# CORS 미들웨어 설정 (main.py의 기존 내용)
# 2. 허용할 출처 목록을 정의합니다.
origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://i13a106.p.ssafy.io:8080", # 예시: 실제 서비스 도메인
    # 필요한 다른 출처들을 여기에 추가
]
from fastapi.middleware.cors import CORSMiddleware # CORSMiddleware 임포트 추가

# 3. CORS 미들웨어를 앱에 추가합니다.
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,       # origins 목록에 있는 출처의 요청을 허용
    allow_credentials=True,      # 쿠키를 포함한 요청을 허용
    allow_methods=["*"],         # 모든 HTTP 메서드 허용 (GET, POST, OPTIONS 등)
    allow_headers=["*"],         # 모든 HTTP 헤더 허용
)


# --- Auth Router ---
auth_router = APIRouter(prefix="/auth", tags=["Authentication"])

@auth_router.post("/patients", response_model=PatientRead, status_code=status.HTTP_201_CREATED)
async def signup_patient_route(payload: PatientCreate, db: AsyncSession = Depends(get_session)):
    """
    환자 회원가입 (Patient Signup)
    """
    # auth_service의 함수를 직접 호출
    await check_id_duplication(db, login_id=payload.user_id, role=Role.USER)
    new_user = await register_patient(db=db, user_data=payload)
    return new_user

@auth_router.post("/doctors", response_model=DoctorRead, status_code=status.HTTP_201_CREATED)
async def signup_doctor_route(payload: DoctorCreate, db: AsyncSession = Depends(get_session)):
    """
    의사 회원가입 (Doctor Signup)
    """
    await check_id_duplication(db, login_id=payload.doctor_login_id, role=Role.DOCTOR)
    new_doctor = await register_doctor(db=db, doctor_data=payload)
    return new_doctor

@auth_router.post("/sessions", response_model=Token)
async def login_for_access_token_route(payload: LoginRequest, db: AsyncSession = Depends(get_session)):
    """
    사용자 로그인 (환자/의사) 및 JWT 토큰 발급
    """
    authenticated_entity = await authenticate_user(
        db,
        login_id=payload.login_id,
        password=payload.password,
        role=payload.role
    )
    if not authenticated_entity:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="잘못된 로그인 ID 또는 비밀번호입니다.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"account_id": authenticated_entity.user_id if payload.role == Role.USER else authenticated_entity.doctor_login_id,
              "role": payload.role.value}
    )
    return {"access_token": access_token, "token_type": "bearer"}

@auth_router.delete("/sessions", status_code=status.HTTP_204_NO_CONTENT)
async def logout_user_route():
    """
    사용자 로그아웃 (클라이언트 측에서 JWT 토큰 삭제 안내)
    참고: 토큰 만료가 없으므로, 클라이언트가 토큰을 삭제하는 것이 유일한 '로그아웃' 방식입니다.
    """
    return

@auth_router.post("/check-duplicate-id", status_code=status.HTTP_200_OK)
async def check_id_duplication_endpoint_route(payload: CheckIdDuplicateRequest, db: AsyncSession = Depends(get_session)):
    """
    아이디 중복 확인
    """
    try:
        await check_id_duplication(db, login_id=payload.login_id, role=payload.role)
        return {"message": "사용 가능한 아이디입니다."}
    except HTTPException as e:
        if e.status_code == status.HTTP_409_CONFLICT:
            return {"message": "이미 존재하는 아이디입니다."}
        raise

@auth_router.post("/verify-password", status_code=status.HTTP_200_OK)
async def verify_password_endpoint_route(
    payload: VerifyPasswordRequest,
    db: AsyncSession = Depends(get_session),
    current_entity_info: dict = Depends(get_current_active_session_info)
):
    """
    현재 로그인된 사용자 (환자 또는 의사)의 비밀번호 재확인
    """
    entity_id = current_entity_info["id"]
    entity_role = current_entity_info["role"]

    is_valid = await verify_password_for_entity(
        db, 
        entity_id=entity_id, 
        role=entity_role, 
        password=payload.password
    )
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="비밀번호가 일치하지 않습니다.",
        )
    return {"message": "비밀번호가 성공적으로 확인되었습니다."}


@auth_router.post("/verify-doctor-license", status_code=status.HTTP_200_OK)
async def request_doctor_license_verification_route(
    payload: DoctorLicenseVerificationRequest,
    db: AsyncSession = Depends(get_session),
    current_entity_info: dict = Depends(get_current_active_session_info)
):
    """
    의사 면허 인증 요청
    (요청 시 바로 is_verified = True로 설정)
    """
    entity_id = current_entity_info["id"]
    entity_role = current_entity_info["role"]

    if entity_role != Role.DOCTOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="의사만 면허 인증을 요청할 수 있습니다."
        )

    if payload.doctor_login_id != entity_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="본인의 면허만 인증할 수 있습니다."
        )

    await request_license_verification(db, doctor_login_id=payload.doctor_login_id, license_id=payload.license_id)
    return {"message": "의사 면허 인증이 성공적으로 처리되었습니다."}


# --- 라우터 등록 ---
app.include_router(auth_router)

# --- 기본 루트 엔드포인트 ---
@app.get("/")
def read_root():
    return {"message": "Server is running successfully!"}


# ==============================================================================
# 5. 서버 실행
# ==============================================================================
if __name__ == "__main__":
    print("--- 5. Starting Uvicorn server ---")
    uvicorn.run(__name__ + ":app", host="0.0.0.0", port=8000, reload=True)