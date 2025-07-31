# app/models/voice_records.py

from typing import Optional, TYPE_CHECKING, List
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy.orm import Mapped
from sqlalchemy import Column, Integer, ForeignKey
import enum

# --- 순환 참조 방지를 위한 타입 체킹 ---
if TYPE_CHECKING:
    from .patients import Patient
    from .a_features import AFeature, AFeatureRead
    from .sentence_features import SentenceFeature, SentenceFeatureRead

# --- Enums ---
# DBML과 일치하도록 Enum 이름과 멤버를 수정합니다.
class recording_type(str, enum.Enum):
    """음성 녹음의 종류"""
    None_ = "None"  # 'None'은 Python 예약어이므로 'None_'으로 사용
    voice_a = "voice_a"
    voice_sentence = "voice_sentence"

# =================================================================
# 1. Voice Record (음성 녹음 원본 정보 - 부모 테이블)
# =================================================================

class VoiceRecordBase(SQLModel):
    """VoiceRecord의 공통 필드"""
    # ondelete="CASCADE" 적용: patient가 삭제되면 voice_record도 함께 삭제됩니다.
    patient_id: int = Field(
        sa_column=Column(Integer, ForeignKey("patient.account_id", ondelete="CASCADE"), nullable=False, index=True)
    )
    
    # ondelete="SET NULL" 적용: 참조하던 record가 삭제되면 이 필드는 NULL로 설정됩니다.
    related_voice_record_id: Optional[int] = Field(
        default=None, sa_column=Column(Integer, ForeignKey("voicerecord.id", ondelete="SET NULL"))
    )
    
    file_path: str = Field(max_length=255)
    type: recording_type = Field(default=recording_type.None_)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class VoiceRecord(VoiceRecordBase, table=True):

    id: Optional[int] = Field(default=None, primary_key=True)
    patient: Mapped["Patient"] = Relationship(back_populates="voice_records")
    a_features: Mapped[Optional["AFeature"]] = Relationship(
        back_populates="record", sa_relationship_kwargs={"cascade": "all, delete-orphan", "uselist": False}
    )
    sentence_features: Mapped[Optional["SentenceFeature"]] = Relationship(
        back_populates="record", sa_relationship_kwargs={"cascade": "all, delete-orphan", "uselist": False}
    )

    # --- 자기 참조 관계 정의 ---
    # 이 기록과 관련된 다른 기록들 (하나의 문장을 여러 번 녹음한 경우)
    # 한 기록은 여러 관련 기록을 가질 수 있으므로 List 형태가 됩니다.
    related_records: Mapped[List["VoiceRecord"]] = Relationship(
        back_populates="parent_record",
        sa_relationship_kwargs=dict(
            remote_side="VoiceRecord.id",
            foreign_keys="VoiceRecord.related_voice_record_id",
        ),
    )
    # 이 기록이 참조하는 부모 기록
    parent_record: Mapped[Optional["VoiceRecord"]] = Relationship(
        back_populates="related_records",
        sa_relationship_kwargs=dict(
            remote_side="VoiceRecord.related_voice_record_id",
            foreign_keys="VoiceRecord.related_voice_record_id",
        ),
    )


class VoiceRecordCreate(SQLModel):
    """VoiceRecord 생성용 스키마"""
    patient_id: int
    file_path: str
    type: recording_type
    related_voice_record_id: Optional[int] = None

class VoiceRecordRead(VoiceRecordBase):
    """VoiceRecord 기본 정보 응답용 스키마"""
    id: int

class VoiceRecordUpdate(SQLModel):
    """VoiceRecord 업데이트용 스키마"""
    type: Optional[recording_type] = None

