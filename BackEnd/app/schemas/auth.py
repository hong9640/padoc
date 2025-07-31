# app/schemas/auth.py
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RoleEnum(str, Enum):
    patient = "patient"
    doctor = "doctor"
    admin = "admin"


class GenderEnum(str, Enum):
    male = "male"
    female = "female"
    other = "other"

# --- 인증 토큰 ---
class Token(BaseModel):
    """로그인 성공 시 반환할 JWT 토큰 정보를 담는 스키마."""
    access_token: str
    token_type: str = "bearer"

# --- 기본 프로필 ---
class AccountProfile(BaseModel):
    """사용자 공통 계정 정보"""

    login_id: str
    full_name: str
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    role: RoleEnum


class PatientProfile(AccountProfile):
    """환자/보호자 프로필 정보 (공통 정보 상속)"""

    role: RoleEnum = Field(RoleEnum.patient, frozen=True)
    address: Optional[str] = None
    gender: Optional[GenderEnum] = None
    age: Optional[int] = None


class DoctorProfile(AccountProfile):
    """의사 프로필 정보 (공통 정보 상속)"""

    role: RoleEnum = Field(RoleEnum.doctor, frozen=True)
    address: Optional[str] = None
    gender: Optional[GenderEnum] = None
    age: Optional[int] = None
    valid_license_id: str
    is_verified: bool = False


# --- 회원가입 ---
class PatientSignup(PatientProfile):
    """환자 회원가입 요청"""

    password: str


class DoctorSignup(DoctorProfile):
    """의사 회원가입 요청"""

    password: str


# --- 로그인 ---
class LoginRequest(BaseModel):
    """로그인 요청"""

    login_id: str
    password: str


class LoginResponse(BaseModel):
    """로그인 응답"""

    access_token: str
    role: RoleEnum
    account_id: int


# --- 기타 인증 ---
class VerifyPasswordRequest(BaseModel):
    password: str


class VerifyDoctorLicenseRequest(BaseModel):
    valid_license_id: str


class CheckDuplicateIdRequest(BaseModel):
    login_id: str


# --- 프로필 수정 ---
class UpdateProfileRequest(BaseModel):
    login_id: Optional[str] = None
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    address: Optional[str] = None
    gender: Optional[GenderEnum] = None
    age: Optional[int] = None


# --- 응답용 프로필 (DB ID 포함) ---
class PatientWithAccountId(PatientProfile):
    """DB ID가 포함된 환자 정보"""

    account_id: int
    model_config = ConfigDict(from_attributes=True)


class DoctorWithAccountId(DoctorProfile):
    """DB ID가 포함된 의사 정보"""

    account_id: int
    model_config = ConfigDict(from_attributes=True)


class PatientList(BaseModel):
    patients: List[PatientWithAccountId]


class DoctorList(BaseModel):
    doctors: List[DoctorWithAccountId]

