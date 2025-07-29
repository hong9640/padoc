# debug_main.py
# 모든 코드를 하나의 파일로 통합한 디버깅용 스크립트

import os
import json
import enum
from contextlib import asynccontextmanager
from datetime import datetime, date, timezone
from typing import Optional, List, AsyncGenerator

import uvicorn
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from jose import jwt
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
    VOICE_A = "voice_a"
    VOICE_SENTENCE = "voice_sentence"

# --- Base and Schema Models ---

class UserBase(SQLModel):
    user_id: str = Field(max_length=255, unique=True, index=True)
    full_name: str = Field(max_length=255)
    email: Optional[str] = Field(max_length=255, default=None, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)
    gender: Optional[Gender] = Field(default=None)
    age: Optional[int] = Field(default=None)

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": func.now()}
    )
    user_doctor_accesses: List["UserDoctorAccess"] = Relationship(back_populates="patient_user")
    voice_informations: List["VoiceInformation"] = Relationship(back_populates="patient")
    doctor_notes_received: List["DoctorNote"] = Relationship(back_populates="patient_for_note")
    calendar_events: List["CalendarEvent"] = Relationship(back_populates="patient")

class UserCreate(UserBase):
    password: str = Field(max_length=255)

class UserRead(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class UserUpdate(SQLModel):
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None)
    phone_number: Optional[str] = Field(max_length=20, default=None)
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
    patient_accesses: List["UserDoctorAccess"] = Relationship(back_populates="doctor_user")
    doctor_notes_written: List["DoctorNote"] = Relationship(back_populates="doctor_for_note")
    user_view_settings: Optional["DoctorUserViewSetting"] = Relationship(back_populates="doctor_settings")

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

class UserDoctorAccessBase(SQLModel):
    patient_id: int
    doctor_id: int
    status: ConnectionStatus = Field(default=ConnectionStatus.PENDING)

class UserDoctorAccess(UserDoctorAccessBase, table=True):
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
    patient_user: "User" = Relationship(back_populates="user_doctor_accesses")
    doctor_user: "Doctor" = Relationship(back_populates="patient_accesses")

class UserDoctorAccessCreate(UserDoctorAccessBase):
    pass

class UserDoctorAccessRead(UserDoctorAccessBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class UserDoctorAccessUpdate(SQLModel):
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
    patient: "User" = Relationship(back_populates="calendar_events")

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
    patient_for_note: "User" = Relationship(back_populates="doctor_notes_received")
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

class DoctorUserViewSettingBase(SQLModel):
    doctor_id: int
    connected_patient_order: List[int] = Field(default_factory=list)
    pending_patient_order: List[int] = Field(default_factory=list)
    unconnected_patient_order: List[int] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class DoctorUserViewSetting(DoctorUserViewSettingBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    doctor_id: int = Field(sa_column=Column(Integer, ForeignKey("doctor.id", ondelete="CASCADE"), unique=True, nullable=False))
    connected_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON))
    pending_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON))
    unconnected_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON))
    updated_at: datetime = Field(sa_column_kwargs={"onupdate": func.now()})
    doctor_settings: "Doctor" = Relationship(back_populates="user_view_settings")

class DoctorUserViewSettingCreate(DoctorUserViewSettingBase):
    pass

class DoctorUserViewSettingRead(DoctorUserViewSettingBase):
    id: int
    model_config = {"from_attributes": True}

class DoctorUserViewSettingUpdate(SQLModel):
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
    patient: "User" = Relationship(back_populates="voice_informations")

class VoiceInformationCreate(SQLModel):
    patient_id: int
    file_path: str
    status: VoiceClass = Field(default=VoiceClass.NONE)

class VoiceInformationRead(VoiceInformationBase):
    id: int
    model_config = {"from_attributes": True}

class VoiceInformationUpdate(SQLModel):
    status: Optional[VoiceClass] = Field(default=None)
    # ... (rest of the fields)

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
    # model_validate is preferred over from_orm for pydantic v2+
    db_user = User.model_validate(user_data)
    db_user.password = hashed_password
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

# ==============================================================================
# 4. FastAPI 앱 및 라우터 설정 (기존 main.py, routers/auth.py 내용)
# ==============================================================================
print("--- 4. Setting up FastAPI app and routers ---")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 시작과 종료 시 처리할 로직"""
    print("--- FastAPI app startup: creating DB tables... ---")
    await create_db_and_tables()
    # 모든 모델 클래스가 정의된 후에 관계를 재설정합니다.
    print("--- Rebuilding model relationships... ---")
    User.model_rebuild()
    Doctor.model_rebuild()
    CalendarEvent.model_rebuild()
    DoctorNote.model_rebuild()
    DoctorUserViewSetting.model_rebuild()
    UserDoctorAccess.model_rebuild()
    VoiceInformation.model_rebuild()
    print("--- Model relationships rebuilt successfully. ---")
    yield
    print("--- FastAPI app shutdown. ---")

app = FastAPI(lifespan=lifespan)

# --- Auth Router ---
auth_router = APIRouter(prefix="/auth", tags=["Authentication"])

@auth_router.post("/patients", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def signup_patient(payload: UserCreate, db: AsyncSession = Depends(get_session)):
    await check_id_duplication(db, login_id=payload.user_id, role=Role.USER)
    new_user = await register_patient(db=db, user_data=payload)
    return new_user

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

