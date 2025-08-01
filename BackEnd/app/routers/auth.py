# app/routers/auth.py
# 개별 모델 파일에서 필요한 스키마를 직접 불러옵니다.

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import JSONResponse
from ..services import auth_service
from app.schemas.auth import PatientSignup, DoctorSignup
from app.schemas.base import SuccessResponse, ErrorResponse
from ..db import get_session
from app.schemas import auth
from datetime import datetime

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
    환자 회원가입
    """
    # 1. ID 중복 확인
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
    
    # 2. 환자 정보 생성 및 DB 저장
    new_patient = await auth_service.register_patient(db=db, patient_data=payload)

    # 2-1. DB 저장 과정에서 오류 발생 시 (e.g., IntegrityError)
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

    # 3. 성공 응답 반환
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
    의사 회원가입
    """
    # 1. ID 중복 확인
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
    
    # 2. 의사 정보 생성 및 DB 저장
    new_doctor = await auth_service.register_doctor(db=db, doctor_data=payload)

    # 2-1. DB 저장 과정에서 오류 발생 시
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

    # 3. 성공 응답 반환
    return SuccessResponse(message="회원가입이 성공적으로 완료되었습니다.")

@router.post("/sessions", response_model=auth.LoginResponse, status_code=status.HTTP_200_OK)
async def login_for_access_token(payload: auth.LoginRequest, db: AsyncSession = Depends(get_session)):
    """
    사용자 로그인 및 JWT 토큰 발급
    
    **1. 구현**
    - 1. 요청받은 `login_id`와 `password`로 사용자 인증을 시도합니다.
    - 2. 인증에 성공하면, 해당 사용자의 정보(ID, 역할)를 담은 JWT 액세스 토큰을 생성합니다.
    - 3. 생성된 토큰과 사용자 정보를 응답 형식에 맞춰 전송합니다.
    
    **2. 예외**
    - 1. 인증에 실패하면(ID 또는 비밀번호 불일치) `401 Unauthorized` 에러를 반환합니다.
    """
    # 1. 사용자 인증
    authenticated_entity = await auth_service.authenticate_user(
        db,
        login_id=payload.login_id,
        password=payload.password,
    )
    # 2-1. 인증 실패 시 예외 처리
    if not authenticated_entity:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="잘못된 로그인 ID 또는 비밀번호입니다.", # 한글 메시지로 변경
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 2. JWT 토큰 생성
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
    사용자 로그아웃
    """
    # 참고: 실제 로그아웃 로직은 클라이언트에서 토큰을 삭제하는 것입니다.
    return SuccessResponse()

@router.post("/check-duplicate-id", status_code=status.HTTP_200_OK)
async def check_id_duplication_endpoint(
    payload: auth.CheckDuplicateIdRequest, 
    db: AsyncSession = Depends(get_session)
):
    """
    아이디 중복 확인
    """
    # 1. ID 중복 확인
    if await auth_service.is_id_duplicate(db, login_id=payload.login_id):
        # 2-1. 중복 시 예외 처리
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="이미 사용 중인 아이디입니다.")
    
    # 2. 사용 가능 시 성공 응답
    return SuccessResponse(message="사용 가능한 아이디입니다.")

@router.post("/verify-password", status_code=status.HTTP_200_OK)
async def verify_password_endpoint(
    payload: auth.VerifyPasswordRequest,
    db: AsyncSession = Depends(get_session),
    current_entity_info: dict = Depends(auth_service.get_current_active_entity_info)
):
    """
    현재 로그인된 사용자의 비밀번호 재확인
    """
    # 1. 사용자 정보 파싱
    entity_id = current_entity_info["id"]
    # 2. 비밀번호 비교
    is_valid = await auth_service.verify_password_for_entity(
        db, 
        entity_id=entity_id, 
        password=payload.password
    )
    
    if not is_valid:
        # 2-1. 불일치 시 예외 처리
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
    의사 면허 번호 확인 및 인증 상태 변경
    """
    # 1. 면허 번호로 의사 조회 및 인증 상태 변경
    was_successful = await auth_service.request_license_verification(
        db, valid_license_id=payload.valid_license_id
    )

    # 2-1. 해당 의사가 없을 경우 예외 처리
    if not was_successful:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="해당 면허 번호를 가진 의사를 찾을 수 없습니다."
        )

    # 3. 성공 응답 반환
    return {"message": "의사 면허 인증이 성공적으로 처리되었습니다."}