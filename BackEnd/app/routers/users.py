from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr
from typing import Optional

# TODO: 실제 사용자 인증 의존성(dependency)으로 교체해야 합니다.
# from ..dependencies import get_current_user

router = APIRouter(
    prefix="/users",
    tags=["users"],
)

# --- Pydantic Models ---
class PatientProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None

@router.get("/me", summary="내 프로필 정보 조회")
async def get_my_profile(current_user: dict = Depends(lambda: {})):
    """현재 로그인된 사용자의 개인 정보를 조회합니다."""
    # TODO: 내 프로필 정보 조회 로직 구현
    return {"username": "testuser", "full_name": "테스트", "phone_number": "010-1234-5678"}

@router.put("/me", summary="내 프로필 정보 수정")
async def update_my_profile(profile_data: PatientProfileUpdate, current_user: dict = Depends(lambda: {})):
    """현재 로그인된 사용자의 개인 정보(전화번호 등)를 수정합니다."""
    # TODO: 내 프로필 정보 수정 로직 구현
    return {"message": "Profile updated successfully", "updated_data": profile_data.dict(exclude_unset=True)}

@router.get("/patients", summary="(의사용) 연결된 환자 목록 조회")
async def get_connected_patients(current_user: dict = Depends(lambda: {})):
    """의사가 자신과 연결이 승인된 환자 목록 전체를 조회합니다."""
    # TODO: 의사와 연결된 환자 목록 조회 로직
    return [
        {"patient_id": 1, "full_name": "김환자", "last_visit": "2024-05-10"},
        {"patient_id": 2, "full_name": "이보호", "last_visit": "2024-05-12"},
    ]


@router.get("/doctors", summary="(환자용) 연결된 의사 목록 조회")
async def get_connected_doctors(current_user: dict = Depends(lambda: {})):
    """환자가 자신과 연결된 의사 목록을 조회합니다."""
    # TODO: 환자와 연결된 의사 목록 조회 로직 구현
    return [
        {"doctor_id": 101, "full_name": "김의사", "hospital": "서울대병원"},
        {"doctor_id": 102, "full_name": "박의사", "hospital": "연세세브란스병원"},
    ]
