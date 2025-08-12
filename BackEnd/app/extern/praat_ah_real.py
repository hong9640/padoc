import io
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import rc
import parselmouth
import app.exceptions as exceptions
import soundfile as sf

# ============================
# 1. 음성 특성 추출 함수
# ============================
def extract_features(voice_data: bytes):
    try:
        samples, sampling_rate = sf.read(io.BytesIO(voice_data))
        snd = parselmouth.Sound(samples, sampling_rate)
        point_process = parselmouth.praat.call(snd, "To PointProcess (periodic, cc)", 75, 500)
        pitch = parselmouth.praat.call(snd, "To Pitch...", 0.0, 75, 500)

        jitter_local = parselmouth.praat.call(point_process, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
        jitter_rap = parselmouth.praat.call(point_process, "Get jitter (rap)", 0, 0, 0.0001, 0.02, 1.3)
        jitter_ppq5 = parselmouth.praat.call(point_process, "Get jitter (ppq5)", 0, 0, 0.0001, 0.02, 1.3)
        jitter_ddp = parselmouth.praat.call(point_process, "Get jitter (ddp)", 0, 0, 0.0001, 0.02, 1.3)

        shimmer_local = parselmouth.praat.call([snd, point_process], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq3 = parselmouth.praat.call([snd, point_process], "Get shimmer (apq3)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq5 = parselmouth.praat.call([snd, point_process], "Get shimmer (apq5)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq11 = parselmouth.praat.call([snd, point_process], "Get shimmer (apq11)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_dda = parselmouth.praat.call([snd, point_process], "Get shimmer (dda)", 0, 0, 0.0001, 0.02, 1.3, 1.6)

        harmonicity = parselmouth.praat.call(snd, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0)
        hnr = parselmouth.praat.call(harmonicity, "Get value at time", (harmonicity.xmin + harmonicity.xmax) / 2, "Linear")
        nhr = 10 ** (-hnr / 10) if hnr and hnr > 0 else 0
        f0 = parselmouth.praat.call(pitch, "Get mean", 0, 0, "Hertz")
        max_f0 = parselmouth.praat.call(pitch, "Get maximum", 0, 0, "Hertz", "Parabolic")
        min_f0 = parselmouth.praat.call(pitch, "Get minimum", 0, 0, "Hertz", "Parabolic")

        return {
            "jitter_local": jitter_local,
            "jitter_rap": jitter_rap,
            "jitter_ppq5": jitter_ppq5,
            "jitter_ddp": jitter_ddp,
            "shimmer_local": shimmer_local,
            "shimmer_apq3": shimmer_apq3,
            "shimmer_apq5": shimmer_apq5,
            "shimmer_apq11": shimmer_apq11,
            "shimmer_dda": shimmer_dda,
            "hnr": hnr,
            "nhr": nhr,
            "f0": f0,
            "max_f0": max_f0,
            "min_f0": min_f0,
        }
    except Exception as e:
        # soundfile에서 지원하지 않는 형식이거나 파일이 손상된 경우 에러 발생 가능
        raise exceptions.BackEndInternalError(f"특징 추출 중 오디오 데이터 처리 오류: {e}")

