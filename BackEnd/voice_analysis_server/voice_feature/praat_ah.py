import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import rc
import parselmouth
import padoc_common.exceptions as exceptions
import soundfile as sf

# Pydantic 모델들을 import 합니다. (실제 경로에 맞게 수정해주세요)
from padoc_common.schemas.features import AhFeatures, JitterMetrics, ShimmerMetrics

# ============================
# 1. 상수 정의 (기존과 동일)
# ============================
PITCH_FLOOR = 75.0
PITCH_CEILING = 500.0
JITTER_SHIMMER_COMMON_ARGS = (0, 0, 0.0001, 0.02, 1.3)
SHIMMER_EXTRA_ARGS = (1.6,)


# ============================
# 2. '아' 발성 특징 추출 함수 (AhFeatures 반환)
# ============================
async def extract_ah_features(voice_data: bytes) -> AhFeatures:
    """
    음성 데이터(bytes)에서 '아' 발성 음향 특성을 추출하여 AhFeatures 모델 객체로 반환합니다.

    Args:
        voice_data (bytes): 분석할 음성 파일의 바이트 데이터입니다.

    Returns:
        AhFeatures: 추출된 음향 특성들이 담긴 Pydantic 모델 객체입니다.

    Raises:
        exceptions.BackEndInternalError: 음성 파일을 처리하는 중 오류가 발생할 경우 발생합니다.
    """
    try:
        # 1. 음성 데이터 로드 및 parselmouth 객체 생성 (기존과 동일)
        samples, sampling_rate = sf.read(io.BytesIO(voice_data))
        snd = parselmouth.Sound(samples, sampling_rate)
        
        point_process = parselmouth.praat.call(snd, "To PointProcess (periodic, cc)", PITCH_FLOOR, PITCH_CEILING)
        pitch = snd.to_pitch(pitch_floor=PITCH_FLOOR, pitch_ceiling=PITCH_CEILING)
        harmonicity = snd.to_harmonicity(minimum_pitch=PITCH_FLOOR)

        # 2. 특성 추출 (기존과 동일)
        jitter_types = ["local", "rap", "ppq5", "ddp"]
        jitter_features = {
            f"jitter_{j_type}": parselmouth.praat.call(point_process, f"Get jitter ({j_type})", *JITTER_SHIMMER_COMMON_ARGS)
            for j_type in jitter_types
        }

        shimmer_types = ["local", "apq3", "apq5", "apq11", "dda"]
        shimmer_features = {
            f"shimmer_{s_type}": parselmouth.praat.call(
                (snd, point_process), f"Get shimmer ({s_type})", *JITTER_SHIMMER_COMMON_ARGS, *SHIMMER_EXTRA_ARGS
            )
            for s_type in shimmer_types
        }

        hnr = parselmouth.praat.call(harmonicity, "Get mean", 0, 0)
        nhr = 10 ** (-hnr / 10) if hnr > 0 else 0.0

        f0 = parselmouth.praat.call(pitch, "Get mean", 0, 0, "Hertz")
        max_f0 = parselmouth.praat.call(pitch, "Get maximum", 0, 0, "Hertz", "Parabolic")
        min_f0 = parselmouth.praat.call(pitch, "Get minimum", 0, 0, "Hertz", "Parabolic")

        other_features = {
            "hnr": hnr,
            "nhr": nhr,
            "f0": f0,
            "max_f0": max_f0,
            "min_f0": min_f0,
        }

        # 3. 추출된 특성들을 AhFeatures 모델 구조에 맞게 재구성하여 반환
        
        # Jitter/Shimmer 딕셔너리에서 'jitter_', 'shimmer_' 접두사를 제거하여
        # JitterMetrics, ShimmerMetrics 모델 필드명과 일치시킵니다.
        jitter_data = {key.replace('jitter_', ''): value for key, value in jitter_features.items()}
        shimmer_data = {key.replace('shimmer_', ''): value for key, value in shimmer_features.items()}

        # 최종 Pydantic 모델 객체를 생성하여 반환합니다.
        # Pydantic이 딕셔너리 데이터를 바탕으로 모델 객체를 생성하고 데이터 유효성 검사를 수행합니다.
        return AhFeatures(
            jitter=jitter_data,  # JitterMetrics 객체로 자동 변환됩니다.
            shimmer=shimmer_data, # ShimmerMetrics 객체로 자동 변환됩니다.
            **other_features
        )

    except Exception as e:
        raise exceptions.BackEndInternalError(f"특징 추출 중 오디오 데이터 처리 오류: {e}")