# app/models/voice_informations.py

from __future__ import annotations
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import Column, ForeignKey, Integer
import enum
from sqlalchemy.orm import Mapped # 1. Mapped 타입을 임포트합니다.

if TYPE_CHECKING:
    from .users import User

class VoiceClass(str, enum.Enum):
    NONE = "None"
    VOICE_A = "voice_a"
    VOICE_SENTENCE = "voice_sentence"

class VoiceInformationBase(SQLModel):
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
    f0: Optional[float] = Field(default=None)
    max_f0: Optional[float] = Field(default=None)
    min_f0: Optional[float] = Field(default=None)
    cpp: Optional[float] = Field(default=None)
    csid: Optional[float] = Field(default=None)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class VoiceInformation(VoiceInformationBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(sa_column=Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True))
    
    # 2. Relationship의 타입 힌트를 Mapped[...]로 감싸줍니다.
    patient: Mapped["User"] = Relationship(back_populates="voice_informations")

class VoiceInformationCreate(SQLModel):
    patient_id: int
    file_path: str
    status: VoiceClass = Field(default=VoiceClass.NONE)

class VoiceInformationRead(VoiceInformationBase):
    id: int
    model_config = {"from_attributes": True}

class VoiceInformationUpdate(SQLModel):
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