# app/models/doctor_user_view_setting.py

from __future__ import annotations # 타입 힌트 순환 참조 문제를 위해 추가
from typing import List, Optional, TYPE_CHECKING
from datetime import datetime, timezone 
from sqlmodel import Field, SQLModel, Relationship 
# from sqlmodel import JSON as SQLModelJSON_Type # <-- 이 임포트는 이제 불필요합니다.
from sqlalchemy import func # onupdate에서 func.now() 사용을 위해 임포트
from sqlalchemy import Column, ForeignKey, Integer # doctor_id의 ForeignKey에 필요
from sqlalchemy.dialects.mysql import JSON # <-- !!! MySQL JSON 타입을 여기서 직접 임포트 !!!

if TYPE_CHECKING:
    from .doctors import Doctor 


# ====================================================================
# DoctorUserViewSetting Table Models
# ====================================================================

class DoctorUserViewSettingBase(SQLModel):
    """
    DoctorUserViewSetting의 기본 Pydantic 스키마.
    API 요청/응답 시 공통적으로 사용되는 필드를 정의하며, 
    Field 속성을 최대한 여기에 집중합니다.
    """
    doctor_id: int 

    # JSON 필드: default_factory=list와 함께 Base에 정의 (Pydantic 유효성 검사용)
    # sa_column은 여기에 붙이지 않습니다.
    connected_patient_order: List[int] = Field(default_factory=list) 
    pending_patient_order: List[int] = Field(default_factory=list)
    unconnected_patient_order: List[int] = Field(default_factory=list)

    # updated_at 필드는 Base에 있습니다.
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DoctorUserViewSettingCreate(DoctorUserViewSettingBase):
    """
    새로운 DoctorUserViewSetting을 생성할 때 사용되는 Pydantic 모델.
    현재는 DoctorUserViewSettingBase와 동일한 필드를 가집니다.
    """
    pass

class DoctorUserViewSetting(DoctorUserViewSettingBase, table=True):
    """
    MySQL의 'doctor_user_view_settings' 테이블에 매핑되는 SQLModel.
    테이블 속성(PK, FK, JSON 타입 매핑, onupdate)을 정의합니다.
    """
    # __tablename__ 줄은 제거되어 SQLModel의 기본 추론 (doctor_user_view_setting)을 따릅니다.

    # id: primary_key는 table=True 모델에만 가능.
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # doctor_id: foreign_key, unique, nullable 속성 때문에 여기서 재정의.
    doctor_id: int = Field(
        sa_column=Column(
            Integer, # 컬럼의 SQLAlchemy 타입 (int는 Integer에 매핑)
            ForeignKey("doctor.id", ondelete="CASCADE"), # ForeignKey 객체를 직접 정의하며 ondelete 지정
            unique=True, # unique는 Column에도 적용
            nullable=False # nullable은 Column에도 적용
        )
    )

    # !!! 수정 부분: JSON 필드들을 여기에 명시적으로 다시 정의하고, !!!
    # !!! sa_column=Column(JSON)을 사용하여 MySQL JSON 타입을 직접 지정합니다. !!!
    connected_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON)) 
    pending_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON))
    unconnected_patient_order: List[int] = Field(default_factory=list, sa_column=Column(JSON))

    # updated_at 필드: table=True 모델에 정의 (Base에 default_factory 있음)
    updated_at: datetime = Field(
        sa_column_kwargs={"onupdate": func.now()}, 
        nullable=False 
    )

    # Doctor 모델과의 관계 설정
    doctor_settings: "Doctor" = Relationship(back_populates="user_view_settings")


class DoctorUserViewSettingRead(DoctorUserViewSettingBase):
    """
    DoctorUserViewSetting 정보를 읽어올 때 (API 응답) 사용되는 Pydantic 모델.
    ID 필드를 포함합니다.
    """
    id: int
    updated_at: datetime # updated_at 필드는 Base에서 상속받으므로 여기에 별도로 정의할 필요 없음
    
    # Pydantic v2 호환성을 위한 설정
    model_config = {
        "from_attributes": True
    }


class DoctorUserViewSettingUpdate(SQLModel):
    """
    DoctorUserViewSetting 정보를 부분적으로 업데이트할 때 사용되는 Pydantic 모델.
    모든 필드는 선택 사항이며, 기본값은 None입니다.
    """
    connected_patient_order: Optional[List[int]] = Field(default=None) 
    pending_patient_order: Optional[List[int]] = Field(default=None)
    unconnected_patient_order: Optional[List[int]] = Field(default=None)