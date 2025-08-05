"""
문장 소리를 분석하여 파킨슨병 관련 특징을 반환하는 AI 모델을 시뮬레이션합니다.
"""
from typing import Dict, Any

class ParkinsonModelService:
    async def analyze_sentence(self, voice_data: bytes) -> Dict[str, Any]:
        if not voice_data:
            raise ValueError("문장 소리 데이터가 없습니다.")

        # TODO: 더미 데이터 반환이므로 이후 수정 필요
        # 파킨슨병 진단 모델 결과 더미 데이터 (SentenceFeaturesResponse 스키마에 맞춤)
        return {
            "cpp": 12.34,
            "csid": 56.78,
            "sampling_data": {
                "sampling_rate": 44100,
                "data_points": [
                    {"energy": 0.9, "frequency": 150.0},
                    {"energy": 0.8, "frequency": 152.3},
                ]
            }
        }

parkinson_model_service = ParkinsonModelService()