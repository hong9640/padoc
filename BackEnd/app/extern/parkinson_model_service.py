"""
문장 소리를 분석하여 파킨슨병 관련 특징을 반환하는 AI 모델을 시뮬레이션합니다.
"""

from typing import Dict, Any
from app.schemas.features import ParkinsonPredictionResult


async def analyze_sentence(voice_data: bytes) -> ParkinsonPredictionResult:
    if not voice_data:
        raise ValueError("문장 소리 데이터가 없습니다.")

    # TODO: 더미 데이터 반환이므로 이후 수정 필요
    # 파킨슨병 진단 모델 결과 더미 데이터 (SentenceScreeningResult 스키마에 맞춤)
    return ParkinsonPredictionResult(**{
        "ai_score": 12,
    })
