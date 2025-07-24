from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel


class VoiceInformation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    patient_id: int = Field(foreign_key="users.id", nullable=False, index=True)
    file_path: str = Field(max_length=255, nullable=False)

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

    classification_result: Optional[str] = Field(max_length=100, default=None) # DBML에 따라 추가

    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow, nullable=False) # DBML에 따라 추가

    patient: "User" = Relationship(back_populates="voice_information")


class VoiceInformationCreate(SQLModel):
    patient_id: int
    file_path: str
    # classification_result와 같은 분석 결과는 생성 시 입력받지 않습니다.
    # 지표 값들도 생성 시점에는 입력받지 않습니다.


class VoiceInformationRead(SQLModel):
    id: int
    patient_id: int
    file_path: str
    jitter_local: Optional[float]
    jitter_rap: Optional[float]
    jitter_ppq5: Optional[float]
    jitter_ddp: Optional[float]
    shimmer_local: Optional[float]
    shimmer_apq3: Optional[float]
    shimmer_apq5: Optional[float]
    shimmer_apq11: Optional[float]
    shimmer_dda: Optional[float]
    hnr: Optional[float]
    nhr: Optional[float]
    classification_result: Optional[str] # DBML에 따라 추가
    created_at: datetime
    updated_at: datetime # DBML에 따라 추가

    class Config:
        from_attributes = True


class VoiceInformationUpdate(SQLModel):
    # 분석 결과는 업데이트 가능하도록 (주로 백그라운드 작업 후 업데이트)
    classification_result: Optional[str] = Field(max_length=100, default=None)
    # 다른 지표들은 일반적으로 업데이트되지 않는다고 가정
    notes: Optional[str] = Field(default=None) # 추가적인 업데이트 가능 필드 예시 (DBML에는 없음)