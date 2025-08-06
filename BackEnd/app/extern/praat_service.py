"""
Praat을 이용한 'a' 소리 분석을 시뮬레이션하는 더미 서비스입니다.
"""

from typing import Dict, Any
from app.schemas.features import AhFeatures, SentenceFeatures


async def analyze_ah_sound(self, voice_data: bytes) -> AhFeatures:
    if not voice_data:
        raise ValueError("'a' 소리 데이터가 없습니다.")

    # TODO: 더미 데이터 반환이므로 이후 수정 필요
    # Praat 분석 결과 더미 데이터 (AFeaturesResponse 스키마에 맞춤)
    return AhFeatures(
        {
            "jitter": {"local": 0.003, "rap": 0.0015, "ppq5": 0.0018, "ddp": 0.0045},
            "shimmer": {
                "local": 0.08,
                "apq3": 0.04,
                "apq5": 0.05,
                "apq11": 0.07,
                "dda": 0.12,
            },
            "hnr": 21.5,
            "nhr": 0.018,
            "f0": 120.5,
            "max_f0": 130.0,
            "min_f0": 110.0,
        }
    )


async def analyze_sentence(self, voice_data: bytes) -> SentenceFeatures:
    if not voice_data:
        raise ValueError("문장 소리 데이터가 없습니다.")

    # TODO: 더미 데이터 반환이므로 이후 수정 필요
    # 파킨슨병 진단 모델 결과 더미 데이터 (SentenceFeaturesResponse 스키마에 맞춤)
    return SentenceFeatures(
        {
            "cpp": 12.34,
            "csid": 56.78,
            "sampling_data": {
                "sampling_rate": 44100,
                "data_points": [
                    {"energy": 0.9, "frequency": 150.0},
                    {"energy": 0.8, "frequency": 152.3},
                ],
            },
        }
    )
