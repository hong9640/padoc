# app/routers/auth.py
# 개별 모델 파일에서 필요한 스키마를 직접 불러옵니다.

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import JSONResponse
from typing import Optional
from ..services import auth_service
from ..models import PatientCreate, PatientRead, DoctorRead, DoctorCreate
from app.schemas.auth import PatientSignup, DoctorSignup
from app.schemas.base import SuccessResponse, ErrorResponse
from ..db import get_session
from app.schemas import auth
from datetime import datetime

# --- API 요청/응답 데이터 유효성 검사용 Pydantic 스키마 정의 ---
# 이 스키마들은 데이터베이스 모델이 아닌, API 통신을 위한 데이터 형식을 정의하고 유효성을 검사합니다.

# class LoginRequest(BaseModel):
#     """로그인 요청 시 사용자의 ID, 비밀번호, 역할을 받는 스키마."""
#     login_id: str
#     password: str
#     # role: User_Role


# class Token(BaseModel):
#     """로그인 성공 시 반환할 JWT 토큰 정보를 담는 스키마."""
#     access_token: str
#     token_type: str = "bearer"

# class CheckIdDuplicateRequest(BaseModel):
#     """아이디 중복 확인 요청 시 ID와 역할을 받는 스키마."""
#     login_id: str
    

# class VerifyPasswordRequest(BaseModel):
#     """비밀번호 재확인 요청 시 비밀번호를 받는 스키마."""
#     password: str

# class DoctorLicenseCheckRequest(BaseModel):
#     valid_license_id: str

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(
        "/patients", 
        response_model=SuccessResponse, 
        status_code=status.HTTP_201_CREATED,
        responses={
        409: {"model": ErrorResponse, "description": "ID가 중복될 경우"}
            }
        )
async def signup_patient(payload: PatientSignup, db: AsyncSession = Depends(get_session)):
    """
    환자 회원가입 (Patient Signup)
    """
    if await auth_service.is_id_duplicate(db, login_id=payload.login_id):
        error_content = ErrorResponse(
            timestamp=datetime.now(),
            status=status.HTTP_409_CONFLICT,
            error="Conflict",
            message="이미 사용 중인 아이디입니다."
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_content.model_dump(mode='json')
        )
    
    new_patient = await auth_service.register_patient(db=db, patient_data=payload)

    if not new_patient:
        error_content = ErrorResponse(
            timestamp=datetime.now(),
            status=status.HTTP_409_CONFLICT,
            error="Conflict",
            message={"아이디가 중복되거나 회원가입 중 오류가 발생했습니다."}
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_content.model_dump(mode='json')
        )

    # 모든 과정이 성공하면 성공 응답을 반환합니다.
    return SuccessResponse(message="회원가입이 성공적으로 완료되었습니다.")


@router.post(
    "/doctors", 
    response_model=SuccessResponse, 
    status_code=status.HTTP_201_CREATED,
    responses={409: {"model": ErrorResponse, "description": "ID가 중복될 경우"}}
)
async def signup_doctor(
    payload: DoctorSignup, 
    db: AsyncSession = Depends(get_session)
):
    """
    의사 회원가입 (Doctor Signup)
    """
    # 아이디가 중복 "될 경우" 에러를 먼저 처리합니다.
    if await auth_service.is_id_duplicate(db, login_id=payload.login_id):
        error_content = ErrorResponse(
            timestamp=datetime.now(),
            status=status.HTTP_409_CONFLICT,
            error="Conflict",
            message="이미 사용 중인 아이디입니다."
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_content.model_dump(mode='json')
        )
    
    new_doctor = await auth_service.register_doctor(db=db, doctor_data=payload)

    if not new_doctor:
        error_content = ErrorResponse(
            timestamp=datetime.now(),
            status=status.HTTP_409_CONFLICT,
            error="Conflict",
            message="회원가입 중 오류가 발생했습니다."
        )

        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_content.model_dump(mode='json')
        )

    # 모든 과정이 성공하면 성공 응답을 반환합니다.
    return SuccessResponse(message="회원가입이 성공적으로 완료되었습니다.")

@router.post("/sessions", response_model=auth.LoginResponse, status_code=status.HTTP_200_OK)
async def login_for_access_token(payload: auth.LoginRequest, db: AsyncSession = Depends(get_session)):
    """
    사용자 로그인 (환자/의사) 및 JWT 토큰 발급
    """
    authenticated_entity = await auth_service.authenticate_user(
        db,
        login_id=payload.login_id,
        password=payload.password,
    )
    if not authenticated_entity:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="잘못된 로그인 ID 또는 비밀번호입니다.", # 한글 메시지로 변경
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Pydantic 모델을 사용하여 토큰 페이로드를 명확하게 정의
    token_payload = auth.TokenPayload(
        sub=str(authenticated_entity.id),
        role=authenticated_entity.role.value
    )
    access_token = auth_service.create_access_token(data=token_payload.model_dump())
    return {
        "access_token": access_token, 
        "account_id": authenticated_entity.id,
        "role": authenticated_entity.role
    }

@router.delete(
        "/sessions", 
        response_model=SuccessResponse,
        status_code=status.HTTP_200_OK)
async def logout_user():
    """
    사용자 로그아웃 (클라이언트 측에서 JWT 토큰 삭제 안내)
    참고: 토큰 만료가 없으므로, 클라이언트가 토큰을 삭제하는 것이 유일한 '로그아웃' 방식입니다.
    """
    return SuccessResponse()

@router.post("/check-duplicate-id", status_code=status.HTTP_200_OK)
async def check_id_duplication_endpoint(
    payload: auth.CheckDuplicateIdRequest, 
    db: AsyncSession = Depends(get_session)
):
    """
    아이디 중복 확인
    - 사용 가능하면 200 OK와 메시지를 반환합니다.
    - 중복되면 409 Conflict 오류를 발생시킵니다.
    """
    await auth_service.is_id_duplicate(db, login_id=payload.login_id)
    return {"message": "사용 가능한 아이디입니다."}

@router.post("/verify-password", status_code=status.HTTP_200_OK)
async def verify_password_endpoint(
    payload: auth.VerifyPasswordRequest,
    db: AsyncSession = Depends(get_session),
    current_entity_info: dict = Depends(auth_service.get_current_active_entity_info)
):
    """
    현재 로그인된 사용자의 비밀번호 재확인
    """
    entity_id = current_entity_info["id"]
    # entity_role = current_entity_info["role"] # <- 이 줄을 삭제합니다.

    # 👇 verify_password_for_entity 호출 시 role 인자를 삭제합니다.
    is_valid = await auth_service.verify_password_for_entity(
        db, 
        entity_id=entity_id, 
        password=payload.password
    )
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="비밀번호가 일치하지 않습니다.",
        )
    return {"message": "비밀번호가 성공적으로 확인되었습니다."}


@router.post("/verify-doctor-license", status_code=status.HTTP_200_OK)
async def verify_and_update_doctor_license(
    payload: auth.DoctorProfile,
    db: AsyncSession = Depends(get_session)
):
    """
    의사 면허 번호를 확인하고, 존재하면 인증 상태를 True로 변경합니다.
    """
    # is_verified를 True로 변경하는 서비스 함수를 호출합니다.
    was_successful = await auth_service.request_license_verification(
        db, valid_license_id=payload.valid_license_id
    )

    # 만약 False가 반환되었다면 (즉, 해당하는 의사가 없다면)
    # 404 Not Found 오류를 발생시킵니다.
    if not was_successful:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="해당 면허 번호를 가진 의사를 찾을 수 없습니다."
        )

    # 성공 시, 원하는 메시지를 반환합니다.
    return {"message": "의사 면허 인증이 성공적으로 처리되었습니다."}