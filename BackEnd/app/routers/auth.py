# app/routers/auth.py

from typing import Optional, Annotated, Union # Optional, Annotated, Union 임포트
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm # 로그인 폼 데이터를 위한 클래스
from pydantic import BaseModel # BaseModel 임포트 추가 (PatientRegister, DoctorRegister, UserLogin, VerifyPassword에 사용)

# 프로젝트 내부 모델 임포트
from app.models.users import UserCreate, UserRead, User # User 모델도 필요
from app.models.doctors import DoctorCreate, DoctorRead, Doctor # Doctor 모델도 필요
from app.models.auth import Token # <-- app/models/auth.py 파일에서 Token 모델 임포트

# 인증 서비스 관련 함수/클래스 임포트
from app.services.auth_service import (
    AuthService,
    get_auth_service,
    get_current_user, # 현재 사용자 조회 의존성
    create_access_token, # <-- auth_service.py에 전역 함수로 정의된 JWT 토큰 생성 함수 임포트
    verify_password # <-- auth_service.py에 전역 함수로 정의된 비밀번호 검증 함수 임포트
)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"], # tags를 "Auth"로 변경 (일관성 유지)
)

# --- Pydantic Models for Request Bodies (user_id로 변경) ---

class PatientRegister(BaseModel):
    user_id: str # <-- username 대신 user_id 사용
    password: str
    full_name: str
    phone_number: str
    email: Optional[str] = None # User 모델에 email이 있다면 추가
    address: Optional[str] = None # User 모델에 address가 있다면 추가

class DoctorRegister(BaseModel):
    user_id: str # <-- username 대신 user_id 사용
    password: str
    full_name: str
    phone_number: str
    license_code: str  # 의사 인증 번호
    email: Optional[str] = None # Doctor 모델에 email이 있다면 추가
    address: Optional[str] = None # Doctor 모델에 address가 있다면 추가

class UserLogin(BaseModel):
    user_id: str # <-- username 대신 user_id 사용
    password: str

class VerifyPassword(BaseModel):
    password: str

# --- API Endpoints ---

@router.post("/register/patient", response_model=UserRead, status_code=status.HTTP_201_CREATED, summary="회원가입(환자, 보호자)")
async def register_patient(
    patient_data: PatientRegister,
    auth_service: AuthService = Depends(get_auth_service)
):
    """사용자가 아이디, 비밀번호, 이름, 전화번호를 입력하여 계정을 생성합니다."""
    # PatientRegister 모델을 UserCreate 모델로 변환하여 서비스에 전달
    user_create = UserCreate(
        user_id=patient_data.user_id,
        password=patient_data.password,
        full_name=patient_data.full_name,
        phone_number=patient_data.phone_number,
        email=patient_data.email,
        address=patient_data.address
    )
    new_user = await auth_service.create_user_account(user_create)
    return new_user

@router.post("/register/doctor", response_model=DoctorRead, status_code=status.HTTP_201_CREATED, summary="회원가입(의사)")
async def register_doctor(
    doctor_data: DoctorRegister,
    auth_service: AuthService = Depends(get_auth_service)
):
    """의사는 일반 사용자와 달리 의사 인증을 해야 계정을 생성할 수 있습니다."""
    # DoctorRegister 모델을 DoctorCreate 모델로 변환하여 서비스에 전달
    doctor_create = DoctorCreate(
        user_id=doctor_data.user_id,
        password=doctor_data.password,
        full_name=doctor_data.full_name,
        phone_number=doctor_data.phone_number,
        license_code=doctor_data.license_code,
        email=doctor_data.email,
        address=doctor_data.address
    )
    new_doctor = await auth_service.create_doctor_account(doctor_create)
    return new_doctor

@router.post("/token", response_model=Token, summary="로그인") # /login 대신 /token 사용 (OAuth2 표준)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], # OAuth2PasswordRequestForm은 username과 password 필드를 사용합니다.
    auth_service: AuthService = Depends(get_auth_service)
):
    """계정 로그인 기능 입니다. JWT 토큰을 반환합니다."""
    # OAuth2PasswordRequestForm의 username 필드를 user_id로 간주하여 인증 시도
    user_or_doctor = await auth_service.authenticate_user(form_data.username, form_data.password)
    if not user_or_doctor:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="사용자 ID 또는 비밀번호가 잘못되었습니다.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # JWT 토큰 생성 (user_id와 role 클레임 포함)
    # create_access_token은 auth_service.py에 정의된 전역 함수이므로 직접 호출합니다.
    role = "user" if isinstance(user_or_doctor, User) else "doctor"
    access_token = create_access_token(data={"sub": user_or_doctor.user_id, "role": role})
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/verify-password", summary="비밀번호 재확인")
async def verify_password_endpoint(
    password_data: VerifyPassword,
    current_user: Annotated[Union[User, Doctor], Depends(get_current_user)], # get_current_user 의존성 사용
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    로그인된 유저의 비밀번호를 한번 더 확인합니다.
    """
    # verify_password는 auth_service.py에 정의된 전역 함수이므로 직접 호출합니다.
    is_match = verify_password(password_data.password, current_user.password) 
    if not is_match:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="비밀번호가 일치하지 않습니다.")
    return {"is_match": True}

# 현재 로그인 사용자 정보 조회 엔드포인트 (추가)
@router.get("/me", response_model=Union[UserRead, DoctorRead], summary="현재 로그인 사용자 정보 조회")
async def read_users_me(
    current_user: Annotated[Union[User, Doctor], Depends(get_current_user)]
):
    """현재 로그인한 사용자 정보를 조회합니다."""
    if isinstance(current_user, User):
        return UserRead.model_validate(current_user)
    else:
        return DoctorRead.model_validate(current_user)
