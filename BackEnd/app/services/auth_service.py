# app/services/auth_service.py

import os
from datetime import datetime, timedelta, timezone
from typing import Optional, Union, Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

# 프로젝트 내부 모듈 임포트
# User, UserCreate, UserRead, UserUpdate 모델은 app/models/users.py에 정의되어 있다고 가정
from app.models.users import User, UserCreate, UserRead, UserUpdate as UserUpdateSchema
# Doctor, DoctorCreate, DoctorRead, DoctorUpdate 모델은 app/models/doctors.py에 정의되어 있다고 가정
from app.models.doctors import Doctor, DoctorCreate, DoctorRead, DoctorUpdate as DoctorUpdateSchema
# db.py는 app/database/db.py에 있다고 가정
from app.db import get_session # 비동기 세션 의존성 (AsyncSession을 yield)
from sqlalchemy.ext.asyncio import AsyncSession # 비동기 세션 타입 임포트

# --- 환경 설정 (Configuration) ---
SECRET_KEY = os.getenv("SECRET_KEY", "your-very-secret-and-complex-key-that-should-be-at-least-32-chars")
ALGORITHM = "HS256"

# --- 비밀번호 해싱 및 검증 (Password Hashing) ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    평문 비밀번호와 해싱된 비밀번호를 비교하여 일치 여부를 반환합니다.
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """
    비밀번호를 해싱하여 반환합니다.
    """
    return pwd_context.hash(password)

# --- JWT 토큰 생성 및 디코딩 (JWT Token Creation & Decoding) ---
# 만료 시간을 설정하지 않도록 expires_delta 매개변수와 exp 클레임 추가 로직을 제거합니다.
def create_access_token(data: dict) -> str:
    """
    주어진 데이터를 사용하여 JWT 액세스 토큰을 생성합니다.
    'sub' 클레임에 사용자 ID (user_id)를 포함하는 것이 일반적입니다.
    만료 시간은 설정하지 않습니다.
    """
    to_encode = data.copy()
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """
    JWT 액세스 토큰을 디코딩하고 유효성을 검증합니다.
    토큰이 유효하지 않거나 만료되었을 경우 None을 반환합니다.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

# --- OAuth2 스키마 설정 ---
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

# --- 인증 서비스 클래스 ---
class AuthService:
    def __init__(self, session: AsyncSession):
        """
        AuthService 인스턴스를 초기화합니다.
        FastAPI의 Depends를 통해 비동기 세션이 주입됩니다.
        """
        self.session = session

    async def get_user_by_user_id(self, user_id: str) -> Optional[User]:
        """
        주어진 user_id (로그인 식별자)로 데이터베이스에서 일반 사용자(환자/보호자) 객체를 조회합니다.
        """
        statement = select(User).where(User.user_id == user_id)
        result = await self.session.exec(statement)
        return result.scalars().first()

    async def get_doctor_by_user_id(self, user_id: str) -> Optional[Doctor]:
        """
        주어진 user_id (로그인 식별자)로 데이터베이스에서 의사 객체를 조회합니다.
        """
        statement = select(Doctor).where(Doctor.user_id == user_id)
        result = await self.session.exec(statement)
        return result.scalars().first()

    async def get_user_by_id(self, id: int) -> Optional[User]:
        """
        주어진 기본 키(id)로 데이터베이스에서 일반 사용자(환자/보호자) 객체를 조회합니다.
        """
        return await self.session.get(User, id)

    async def get_doctor_by_id(self, id: int) -> Optional[Doctor]:
        """
        주어진 기본 키(id)로 데이터베이스에서 의사 객체를 조회합니다.
        """
        return await self.session.get(Doctor, id)

    async def create_user_account(self, user_in: UserCreate) -> UserRead:
        """
        새로운 일반 사용자(환자/보호자) 계정을 생성하고 데이터베이스에 저장합니다.
        비밀번호 해싱, user_id 중복 검사를 포함합니다.
        """
        # 1. user_id 중복 확인
        existing_user = await self.get_user_by_user_id(user_in.user_id)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="사용자 ID가 이미 존재합니다."
            )
        user_data = user_in.model_dump()
        
        # 2. 비밀번호 해싱
        hashed_password = get_password_hash(user_in.password)
        user_data["password"] = hashed_password
        
        # 3. User 객체 생성 및 비밀번호 업데이트
        db_user = User(**user_data)

        # 4. 데이터베이스에 추가 및 커밋
        self.session.add(db_user)
        try:
            await self.session.commit() # 비동기 커밋
            await self.session.refresh(db_user) # 최신 상태로 새로고침 (ID 등 자동 생성 필드 반영)
            return UserRead.model_validate(db_user) # 안전하게 UserRead 모델로 반환
        except Exception as e:
            await self.session.rollback() # 오류 발생 시 롤백
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"사용자 계정 생성 실패: {e}")

    async def create_doctor_account(self, doctor_in: DoctorCreate) -> DoctorRead:
        """
        새로운 의사 계정을 생성하고 데이터베이스에 저장합니다.
        비밀번호 해싱, user_id 중복 검사, 면허 번호 유효성 검사를 포함합니다.
        """
        # 1. 의사 user_id 중복 확인
        existing_doctor = await self.get_doctor_by_user_id(doctor_in.user_id) # doctor_in.user_id 사용
        if existing_doctor:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="의사 ID가 이미 존재합니다."
            )
        
        # 2. (확인 필요) 의사 면허 번호 유효성 검증 로직 (여기서는 간단히 True로 가정)
        # 실제로는 외부 API 호출 또는 DB 조회 등을 통해 유효성을 검증해야 합니다.
        is_valid_license = True
        if not is_valid_license:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="유효하지 않은 면허 코드입니다.")

        doctor_data = doctor_in.model_dump()
        # 3. 비밀번호 해싱
        hashed_password = get_password_hash(doctor_in.password)
        doctor_data["password"] = hashed_password

        # 4. Doctor 객체 생성 및 DB 저장
        db_doctor = Doctor(**doctor_data)
        db_doctor.is_verified = False

        self.session.add(db_doctor)
        try:
            await self.session.commit()
            await self.session.refresh(db_doctor)
            return DoctorRead.model_validate(db_doctor)
        except Exception as e:
            await self.session.rollback()
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"의사 계정 생성 실패: {e}")

    async def authenticate_user(self, user_id: str, password: str) -> Optional[Union[User, Doctor]]:
        """
        주어진 user_id (로그인 식별자)와 비밀번호로 일반 사용자 또는 의사를 인증합니다.
        """
        # 1. 일반 사용자(환자/보호자) 테이블에서 사용자 조회 및 인증
        user = await self.get_user_by_user_id(user_id) # user_id로 조회
        if user and verify_password(password, user.password):
            return user

        # 2. 의사 테이블에서 사용자 조회 및 인증
        doctor = await self.get_doctor_by_user_id(user_id) # user_id로 조회
        if doctor and verify_password(password, doctor.password):
            return doctor

        # 3. 인증 실패
        return None

    async def update_user_info(self, user_id_pk: int, user_update: UserUpdateSchema) -> UserRead:
        """
        일반 사용자(환자/보호자)의 정보를 업데이트합니다.
        비밀번호 변경 로직 포함 (프론트에서 2차 확인 후 단일 password 필드 전달 가정).
        user_id_pk는 DB의 기본 키(id)입니다.
        """
        db_user = await self.get_user_by_id(user_id_pk) # 기본 키(id)로 조회

        if not db_user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="사용자를 찾을 수 없습니다.")

        update_data = user_update.model_dump(exclude_unset=True)

        if "password" in update_data and update_data["password"] is not None:
            hashed_password = get_password_hash(update_data["password"])
            db_user.password = hashed_password
            del update_data["password"] # 이미 처리했으므로 덤프 데이터에서 제거

        for key, value in update_data.items():
            setattr(db_user, key, value)
        
        db_user.updated_at = datetime.now(timezone.utc)

        self.session.add(db_user)
        try:
            await self.session.commit()
            await self.session.refresh(db_user)
            return UserRead.model_validate(db_user)
        except Exception as e:
            await self.session.rollback()
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"사용자 정보 업데이트 실패: {e}")

    async def update_doctor_info(self, doctor_id_pk: int, doctor_update: DoctorUpdateSchema) -> DoctorRead:
        """
        의사 정보를 업데이트합니다.
        비밀번호 변경 로직 포함.
        doctor_id_pk는 DB의 기본 키(id)입니다.
        """
        db_doctor = await self.get_doctor_by_id(doctor_id_pk) # 기본 키(id)로 조회

        if not db_doctor:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="의사를 찾을 수 없습니다.")

        update_data = doctor_update.model_dump(exclude_unset=True)

        if "password" in update_data and update_data["password"] is not None:
            hashed_password = get_password_hash(update_data["password"])
            db_doctor.password = hashed_password
            del update_data["password"]

        for key, value in update_data.items():
            setattr(db_doctor, key, value)
        
        db_doctor.updated_at = datetime.now(timezone.utc)

        self.session.add(db_doctor)
        try:
            await self.session.commit()
            await self.session.refresh(db_doctor)
            return DoctorRead.model_validate(db_doctor)
        except Exception as e:
            await self.session.rollback()
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"의사 정보 업데이트 실패: {e}")


# --- FastAPI 의존성 주입을 위한 함수들 ---

async def get_auth_service(session: AsyncSession = Depends(get_session)) -> AuthService:
    return AuthService(session)

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service)
) -> Union[User, Doctor]:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="유효하지 않은 인증 정보입니다.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
        if payload is None:
            raise credentials_exception
        
        # JWT 페이로드의 'sub' 클레임은 user_id (문자열)를 포함합니다.
        user_id_from_token: str = payload.get("sub") 
        role: Optional[str] = payload.get("role") # 토큰 페이로드에서 역할 추출 (선택 사항)

        if user_id_from_token is None:
            raise credentials_exception
        
        # 역할(role)에 따라 다른 테이블에서 user_id로 사용자 조회
        if role == "doctor":
            user_or_doctor = await auth_service.get_doctor_by_user_id(user_id_from_token)
        else: # 기본값은 user
            user_or_doctor = await auth_service.get_user_by_user_id(user_id_from_token)
        
        if user_or_doctor is None:
            raise credentials_exception
        return user_or_doctor
    except JWTError:
        raise credentials_exception

async def get_current_active_user(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    if not isinstance(current_user, User):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="일반 사용자만 접근 가능합니다.")
    return current_user

async def get_current_active_doctor(current_doctor: Annotated[Doctor, Depends(get_current_user)]) -> Doctor:
    if not isinstance(current_doctor, Doctor):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="의사만 접근 가능합니다.")
    return current_doctor
