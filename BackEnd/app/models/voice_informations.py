# voice_information.py
from __future__ import annotations
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import Column, ForeignKey, Integer 
import enum
if TYPE_CHECKING:
    from .users import User

class VoiceClass(str, enum.Enum):
    NONE = "None"
    VOICE_A = "voice_a"       # '아' 소리
    VOICE_SENTENCE = "voice_sentence" # 문장 소리 

class VoiceInformationBase(SQLModel):
    """
    VoiceInformation의 기본 Pydantic 스키마.
    API 요청/응답 시 공통적으로 사용되는 필드를 정의하며, 
    Field 속성을 최대한 여기에 집중합니다.
    """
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
    f0: Optional[float] = Field(default=None) # 기본 주파수
    max_f0: Optional[float] = Field(default=None) # 최대 기본 주파수
    min_f0: Optional[float] = Field(default=None) # 최소 기본 주파수
    cpp: Optional[float] = Field(default=None) # CPP
    csid: Optional[float] = Field(default=None) # CSID

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class VoiceInformation(VoiceInformationBase, table=True):
    """
    MySQL의 'voice_informations' 테이블에 매핑되는 SQLModel.
    환자의 음성 기록 및 분석 결과를 저장합니다.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(
        sa_column=Column(
            Integer, # 컬럼의 SQLAlchemy 타입
            ForeignKey("user.id", ondelete="CASCADE"), # ForeignKey 객체를 직접 정의하며 ondelete 지정
            nullable=False,
            index=True
        )
    )
    patient: User = Relationship(back_populates="voice_informations")


class VoiceInformationCreate(SQLModel):
    """
    새로운 VoiceInformation을 생성할 때 사용되는 Pydantic 모델.
    주석에 따라 초기에는 patient_id, file_path, status만 받습니다.
    분석 지표는 나중에 업데이트됩니다.
    """
    patient_id: int
    file_path: str
    status: VoiceClass = Field(default=VoiceClass.NONE)


class VoiceInformationRead(VoiceInformationBase):
    """
    VoiceInformation 정보를 읽어올 때 (API 응답) 사용되는 Pydantic 모델.
    ID 필드를 포함합니다.
    """
    id: int

    # Pydantic v2 호환성을 위한 설정
    model_config = {
        "from_attributes": True
    }


class VoiceInformationUpdate(SQLModel):
    """
    VoiceInformation 정보를 부분적으로 업데이트할 때 사용되는 Pydantic 모델.
    주로 분석 지표와 status를 업데이트하는 용도입니다.
    모든 필드는 Optional로 정의합니다.
    """
    # 상태도 업데이트 가능하도록
    status: Optional[VoiceClass] = Field(default=None) 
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