# app/routers/auth.py
# 개별 모델 파일에서 필요한 스키마를 직접 불러옵니다.

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from ..services import auth_service
from ..models import PatientCreate, PatientRead, DoctorRead, DoctorCreate # DoctorCreate 임포트 확인
from ..db import get_session

# --- API 요청/응답 데이터 유효성 검사용 Pydantic 스키마 정의 ---
# 이 스키마들은 데이터베이스 모델이 아닌, API 통신을 위한 데이터 형식을 정의하고 유효성을 검사합니다.

class LoginRequest(BaseModel):
    """로그인 요청 시 사용자의 ID, 비밀번호, 역할을 받는 스키마."""
    login_id: str
    password: str
    role: auth_service.Role

class Token(BaseModel):
    """로그인 성공 시 반환할 JWT 토큰 정보를 담는 스키마."""
    access_token: str
    token_type: str = "bearer"

class CheckIdDuplicateRequest(BaseModel):
    """아이디 중복 확인 요청 시 ID와 역할을 받는 스키마."""
    login_id: str
    role: auth_service.Role

class VerifyPasswordRequest(BaseModel):
    """비밀번호 재확인 요청 시 비밀번호를 받는 스키마."""
    password: str

class DoctorLicenseVerificationRequest(BaseModel):
    """의사 면허 인증 요청 시 의사 로그인 ID와 면허 ID를 받는 스키마."""
    doctor_login_id: str
    license_id: str

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/patients", response_model=PatientRead, status_code=status.HTTP_201_CREATED)
async def signup_patient(payload: PatientCreate, db: AsyncSession = Depends(get_session)):
    """
    환자 회원가입 (Patient Signup)
    """
    await auth_service.check_id_duplication(db, login_id=payload.user_id, role=auth_service.Role.USER)
    new_user = await auth_service.register_patient(db=db, user_data=payload)
    return new_user

@router.post("/doctors", response_model=DoctorRead, status_code=status.HTTP_201_CREATED)
async def signup_doctor(payload: DoctorCreate, db: AsyncSession = Depends(get_session)):
    """
    의사 회원가입 (Doctor Signup)
    """
    await auth_service.check_id_duplication(db, login_id=payload.doctor_login_id, role=auth_service.Role.DOCTOR)
    new_doctor = await auth_service.register_doctor(db=db, doctor_data=payload)
    return new_doctor

@router.post("/sessions", response_model=Token)
async def login_for_access_token(payload: LoginRequest, db: AsyncSession = Depends(get_session)):
    """
    사용자 로그인 (환자/의사) 및 JWT 토큰 발급
    """
    authenticated_entity = await auth_service.authenticate_user(
        db,
        login_id=payload.login_id,
        password=payload.password,
        role=payload.role
    )
    if not authenticated_entity:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="잘못된 로그인 ID 또는 비밀번호입니다.", # 한글 메시지로 변경
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 토큰에 subject (sub)와 role 클레임 포함
    access_token = auth_service.create_access_token(
        data={"sub": authenticated_entity.user_id if payload.role == auth_service.Role.USER else authenticated_entity.doctor_login_id,
              "role": payload.role.value} # role.value를 사용하여 문자열로 저장
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.delete("/sessions", status_code=status.HTTP_204_NO_CONTENT)
async def logout_user():
    """
    사용자 로그아웃 (클라이언트 측에서 JWT 토큰 삭제 안내)
    참고: 토큰 만료가 없으므로, 클라이언트가 토큰을 삭제하는 것이 유일한 '로그아웃' 방식입니다.
    """
    return

@router.post("/check-duplicate-id", status_code=status.HTTP_200_OK)
async def check_id_duplication_endpoint(payload: CheckIdDuplicateRequest, db: AsyncSession = Depends(get_session)):
    """
    아이디 중복 확인
    """
    try:
        await auth_service.check_id_duplication(db, login_id=payload.login_id, role=payload.role)
        return {"message": "사용 가능한 아이디입니다."} # 한글 메시지로 변경
    except HTTPException as e:
        if e.status_code == status.HTTP_409_CONFLICT:
            return {"message": "이미 존재하는 아이디입니다."} # 한글 메시지로 변경
        raise

@router.post("/verify-password", status_code=status.HTTP_200_OK)
async def verify_password_endpoint(
    payload: VerifyPasswordRequest,
    db: AsyncSession = Depends(get_session),
    current_entity_info: dict = Depends(auth_service.get_current_active_entity_info)
):
    """
    현재 로그인된 사용자 (환자 또는 의사)의 비밀번호 재확인
    """
    entity_id = current_entity_info["id"]
    entity_role = current_entity_info["role"]

    is_valid = await auth_service.verify_password_for_entity(
        db, 
        entity_id=entity_id, 
        role=entity_role, 
        password=payload.password
    )
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="비밀번호가 일치하지 않습니다.", # 한글 메시지로 변경
        )
    return {"message": "비밀번호가 성공적으로 확인되었습니다."} # 한글 메시지로 변경


@router.post("/verify-doctor-license", status_code=status.HTTP_200_OK)
async def request_doctor_license_verification(
    payload: DoctorLicenseVerificationRequest,
    db: AsyncSession = Depends(get_session),
    current_entity_info: dict = Depends(auth_service.get_current_active_entity_info)
):
    """
    의사 면허 인증 요청
    (요청 시 바로 is_verified = True로 설정)
    """
    entity_id = current_entity_info["id"]
    entity_role = current_entity_info["role"]

    # 현재 로그인된 주체가 의사가 아니라면 권한 없음
    if entity_role != auth_service.Role.DOCTOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="의사만 면허 인증을 요청할 수 있습니다." # 한글 메시지로 변경
        )

    # 요청된 doctor_login_id가 현재 인증된 의사의 ID와 일치하는지 확인 (선택적 보안 강화)
    if payload.doctor_login_id != entity_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="본인의 면허만 인증할 수 있습니다." # 한글 메시지로 변경
        )

    await auth_service.request_license_verification(db, doctor_login_id=payload.doctor_login_id, license_id=payload.license_id)
    return {"message": "의사 면허 인증이 성공적으로 처리되었습니다."} # 한글 메시지로 변경