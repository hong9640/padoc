from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

# TODO: 실제 사용자 인증 의존성(dependency)으로 교체해야 합니다.
# from ..dependencies import get_current_user

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

# --- Pydantic Models for Request Bodies ---

class PatientRegister(BaseModel):
    username: str
    password: str
    full_name: str
    phone_number: str

class DoctorRegister(BaseModel):
    username: str
    password: str
    full_name: str
    phone_number: str
    license_code: str  # 의사 인증 번호

class PatientLogin(BaseModel):
    username: str
    password: str

class VerifyPassword(BaseModel):
    password: str

# --- API Endpoints ---

@router.post("/register/patient", summary="회원가입(환자, 보호자)")
async def register_patient(patient_data: PatientRegister):
    """사용자가 아이디, 비밀번호, 이름, 전화번호를 입력하여 계정을 생성합니다."""
    # TODO: 환자/보호자 회원가입 로직 구현
    return {"message": "Patient registered successfully"}

@router.post("/register/doctor", summary="회원가입(의사)")
async def register_doctor(doctor_data: DoctorRegister):
    """의사는 일반 사용자와 달리 의사 인증을 해야 계정을 생성할 수 있습니다."""
    # TODO: 의사 회원가입 로직 구현
    return {"message": "Doctor registered successfully"}

@router.post("/login", summary="로그인")
async def login(user_data: PatientLogin):
    """계정 로그인 기능 입니다."""
    # TODO: 로그인 로직 구현 및 JWT 토큰 반환
    return {"access_token": "your_jwt_token", "token_type": "bearer"}

@router.post("/verify-password", summary="비밀번호 재확인")
async def verify_password(password_data: VerifyPassword, current_user: dict = Depends(lambda: {})):
    """
    로그인된 유저의 비밀번호를 한번 더 확인합니다.
    **참고**: 명세에는 GET으로 되어 있으나, 비밀번호와 같은 민감 정보를
    전송해야 하므로 보안상 POST를 사용하는 것이 표준적입니다.
    """
    # TODO: 비밀번호 재확인 로직 구현
    return {"is_match": True}

