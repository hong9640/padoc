# app/services/screening_service.py

import os
import shutil
from fastapi import UploadFile, HTTPException, status
from sqlmodel import Session
from typing import Optional, Dict, Any

# 데이터베이스 모델 임포트
from app.models.voice_records import VoiceRecord, recording_type
from app.models.a_features import AFeatures
from app.models.sentence_features import SentenceFeatures

class ScreeningService:
    def _save_voice_file(self, file: UploadFile, patient_id: int) -> str:
        """음성 파일을 서버에 저장하고 경로를 반환합니다."""
        upload_dir = f"uploads/patient_{patient_id}"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return file_path

    def _analyze_voice(self, file_path: str, type: recording_type) -> Dict[str, Any]:
        """음성 파일을 분석하는 가상 함수. 실제 분석 코드로 대체되어야 합니다."""
        print(f"Analyzing {file_path} for type {type.value}...")
        if type == recording_type.voice_a:
            return {
                "a_features": {
                    "jitter_local": 0.003, "jitter_rap": 0.001, "jitter_ppq5": 0.0015, "jitter_ddp": 0.003,
                    "shimmer_local": 0.02, "shimmer_apq3": 0.01, "shimmer_apq5": 0.012, "shimmer_apq11": 0.018, "shimmer_dda": 0.03,
                    "hnr": 21.0, "nhr": 0.015, "f0": 120.5, "max_f0": 130.0, "min_f0": 110.0
                }
            }
        elif type == recording_type.voice_sentence:
            return {
                "sentence_features": {
                    "cpp": 15.5, "csid": 25.1,
                    "sampling_data": {"sampling_rate": 44100, "data_points": [{"energy": 0.9, "frequency": 150.0}]}
                }
            }
        return {}

    def create_screening_record(
        self,
        db: Session,
        patient_id: int,
        voice_file: UploadFile,
        type: recording_type,
        related_voice_record_id: Optional[int]
    ) -> VoiceRecord:
        """
        스크리닝 프로세스를 실행하고, 생성된 VoiceRecord DB 객체를 반환합니다.
        """
        # 1. 파일 저장
        file_path = self._save_voice_file(voice_file, patient_id)

        # 2. 음성 분석
        analysis_result = self._analyze_voice(file_path, type)
        if not analysis_result:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported recording type for analysis.")

        # 3. DB 객체 생성 및 관계 연결
        voice_record = VoiceRecord(
            patient_id=patient_id,
            file_path=file_path,
            type=type,
            related_voice_record_id=related_voice_record_id
        )
        if "a_features" in analysis_result:
            voice_record.a_features = AFeatures(**analysis_result["a_features"])
        if "sentence_features" in analysis_result:
            voice_record.sentence_features = SentenceFeatures(**analysis_result["sentence_features"])

        # 4. DB 저장
        db.add(voice_record)
        db.commit()
        db.refresh(voice_record)
        
        # 5. 생성된 DB 객체 반환
        return voice_record

# 의존성 주입을 위한 서비스 인스턴스
screening_service = ScreeningService()
