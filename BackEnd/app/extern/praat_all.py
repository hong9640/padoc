import os, json
from typing import Dict, Any, Optional
import numpy as np
import parselmouth
from parselmouth.praat import call

# ========= 파라미터 =========
PITCH_FLOOR = 75
PITCH_CEIL = 600

# cpp 수동계산 파라미터 (Praat Get cpp 기본값에 맞춘 근사)
FRAME_LEN = 0.05   # 50 ms
HOP_LEN   = 0.025  # 25 ms
QUEF_MIN_HZ = 60   # peak prominence 계산용 pitch 범위 하한
QUEF_MAX_HZ = 330  # 상한
SMOOTH_WIN = 5     # CPP 시퀀스 이동평균 윈도우(프레임 단위, 대략 5프레임=125ms)

# L/H ratio 경계(Hz)
LH_SPLIT_HZ = 4000.0

# ========= 도우미 =========
def _frame_times(snd: parselmouth.Sound, frame_len: float, hop_len: float):
    t0, t1 = snd.xmin, snd.xmax
    t = t0
    while t + frame_len <= t1:
        yield t, t + frame_len
        t += hop_len

def _extract_mono(snd: parselmouth.Sound) -> parselmouth.Sound:
    if snd.n_channels == 2:
        # 1채널만 사용(왼쪽)
        return call(snd, "Extract one channel...", 1)
    return snd

def _cpp_slice(snd: parselmouth.Sound, time_point: float) -> float:
    # Praat: To Cepstrum (slice) time, pre_emphasis_from(Hz)
    ceps = call(snd, "To Cepstrum (slice)", time_point, 50.0)
    # Praat: Get peak prominence (quef-min, quef-max in Hz, interpolation)
    cpp_val = call(ceps, "Get peak prominence", QUEF_MIN_HZ, QUEF_MAX_HZ, "Parabolic")
    return float(np.nan_to_num(cpp_val))

def compute_cpp_manual(snd: parselmouth.Sound) -> float:
    """0.4.6처럼 Get cpp가 없을 때: 프레임별 CPP -> 이동평균 -> 평균."""
    snd = _extract_mono(snd)
    cpp_series = []
    for t0, t1 in _frame_times(snd, FRAME_LEN, HOP_LEN):
        # 프레임 중앙 시점에서 slice-CPP
        mid = (t0 + t1) / 2.0
        try:
            cpp_series.append(_cpp_slice(snd, mid))
        except Exception:
            cpp_series.append(np.nan)
    arr = np.array(cpp_series, dtype=float)
    arr = np.nan_to_num(arr, nan=np.nanmedian(arr) if np.isfinite(np.nanmedian(arr)) else 0.0)

    # 간단한 이동평균 스무딩 (근사)
    if len(arr) >= SMOOTH_WIN:
        kernel = np.ones(SMOOTH_WIN) / SMOOTH_WIN
        arr = np.convolve(arr, kernel, mode="same")

    # 전체 평균을 cpp 근사로 사용
    return float(np.mean(arr)) if len(arr) else float("nan")

def compute_lh_ratio_series(snd: parselmouth.Sound) -> np.ndarray:
    """프레임별 L/H ratio(dB). 프레임 스펙트럼을 numpy FFT로 계산."""
    snd = _extract_mono(snd)
    sr = snd.sampling_frequency
    signal = snd.values[0]  # mono
    lh_db_list = []

    # 샘플 인덱스 단위 프레임
    frame_n = int(round(FRAME_LEN * sr))
    hop_n   = int(round(HOP_LEN   * sr))

    if frame_n <= 0 or hop_n <= 0:
        return np.array([])

    # 한 프레임씩
    for start in range(0, len(signal) - frame_n + 1, hop_n):
        frame = signal[start:start+frame_n]
        # 해밍 윈도우
        win = np.hamming(len(frame))
        x = frame * win

        # rFFT
        spec = np.fft.rfft(x)
        mag2 = (np.abs(spec) ** 2)  # power

        freqs = np.fft.rfftfreq(len(x), d=1.0/sr)

        # L/H band 분리
        low_mask  = freqs <= LH_SPLIT_HZ
        high_mask = freqs >  LH_SPLIT_HZ

        # 에너지(합) 계산. 0 방지용 에플실론
        low_e  = float(np.sum(mag2[low_mask]))  + 1e-12
        high_e = float(np.sum(mag2[high_mask])) + 1e-12

        # L/H ratio in dB = 10*log10(L/H)
        lh_db = 10.0 * np.log10(low_e / high_e)
        lh_db_list.append(lh_db)

    return np.array(lh_db_list, dtype=float)

def estimate_csid_awan2016(cpp: float, lh_series_db: np.ndarray) -> float:
    """
    Awan et al., 2016 (J Voice) connected speech 회귀식 기반 CSID 계산
      CSID = 154.59 - 10.39*CPP - 1.08*(L/H) - 3.71*SD(L/H)
    ※ 여기서는 CPP 대신 cpp(스무딩 CPP)를 대입하여 근사값을 구합니다.
       ADSV와 절대 동일 값은 보장되지 않음을 해석 시 명시하세요.
    """
    if lh_series_db.size == 0 or not np.isfinite(cpp):
        return float("nan")
    lh_mean = float(np.mean(lh_series_db))
    lh_sd   = float(np.std(lh_series_db, ddof=1)) if lh_series_db.size > 1 else 0.0
    csid = 154.59 - (10.39 * cpp) - (1.08 * lh_mean) - (3.71 * lh_sd)
    return float(csid)


# ========= 메인 추출 함수 =========
def extract_sentence_features_with_cpp_csid(file_path: str) -> Optional[Dict[str, Any]]:
    try:
        if not os.path.exists(file_path):
            print(f"Error: file not found: {file_path}")
            return None

        snd = parselmouth.Sound(file_path)
        snd = _extract_mono(snd)

        # ----- 기존 지표들 -----
        point_process = call(snd, "To PointProcess (periodic, cc)", PITCH_FLOOR, PITCH_CEIL)

        jitter_local = call(point_process, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
        jitter_rap   = call(point_process, "Get jitter (rap)",    0, 0, 0.0001, 0.02, 1.3)
        jitter_ppq5  = call(point_process, "Get jitter (ppq5)",   0, 0, 0.0001, 0.02, 1.3)
        jitter_ddp   = call(point_process, "Get jitter (ddp)",    0, 0, 0.0001, 0.02, 1.3)

        shimmer_local = call([snd, point_process], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq3  = call([snd, point_process], "Get shimmer (apq3)",  0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq5  = call([snd, point_process], "Get shimmer (apq5)",  0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq11 = call([snd, point_process], "Get shimmer (apq11)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_dda   = call([snd, point_process], "Get shimmer (dda)",   0, 0, 0.0001, 0.02, 1.3, 1.6)

        harmonicity = call(snd, "To Harmonicity (cc)", 0.01, PITCH_FLOOR, 0.1, 1.0)
        mid_time = (harmonicity.xmin + harmonicity.xmax) / 2
        hnr = call(harmonicity, "Get value at time", mid_time, "Linear")
        nhr = (10 ** (-hnr / 10)) if (hnr is not None and hnr > 0) else None

        # ----- cpp (우선 공식 명령 시도 → 실패 시 수동 근사) -----
        cpp = None
        try:
            pcep = call(snd, "To PowerCepstrogram", PITCH_FLOOR, PITCH_CEIL)
            cpp = call(pcep, "Get cpp", 0, 0, QUEF_MIN_HZ, QUEF_MAX_HZ, FRAME_LEN, HOP_LEN, "Parabolic", 0.0)
            cpp = float(np.nan_to_num(cpp))
        except Exception:
            # 0.4.6 등에서 Get cpp가 없을 때: 수동 계산
            cpp = compute_cpp_manual(snd)

        # ----- L/H ratio(프레임) 및 CSID(연속발화식) 근사 -----
        lh_series = compute_lh_ratio_series(snd)  # dB
        csid_val  = estimate_csid_awan2016(cpp, lh_series)

        # ----- Intensity/Pitch 추가 정보 -----
        intensity = call(snd, "To Intensity...", 100, 0.0, True)
        pitch     = call(snd, "To Pitch...", 0.0, PITCH_FLOOR, PITCH_CEIL)
        mean_energy    = float(np.nan_to_num(call(intensity, "Get mean", 0, 0, "energy")))
        mean_frequency = float(np.nan_to_num(call(pitch, "Get mean", 0, 0, "Hertz")))
        sampling_rate  = float(snd.sampling_frequency)

        return {
            "a_features": {
                "jitter":  {"local": jitter_local, "rap": jitter_rap, "ppq5": jitter_ppq5, "ddp": jitter_ddp},
                "shimmer": {"local": shimmer_local, "apq3": shimmer_apq3, "apq5": shimmer_apq5, "apq11": shimmer_apq11, "dda": shimmer_dda},
                "hnr": hnr, "nhr": nhr
            },
            "sentence_features": {
                "cpp": cpp,         # cpp (수동 근사 or 공식)
                # "lh_ratio_mean_db": float(np.mean(lh_series)) if lh_series.size else None,
                # "lh_ratio_sd_db":   float(np.std(lh_series, ddof=1)) if lh_series.size > 1 else None,
                "csid": csid_val,  # 근사치 (ADSV 동일 아님)
                "sampling_data": {
                    "sampling_rate": sampling_rate,
                    "data_points": [
                        {
                            "energy": mean_energy,
                            "frequency": mean_frequency,
                        }
                    ]
                },
            }
        }

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        return None

# # ========== 사용 예시 ==========
# if __name__ == "__main__":
#     path = "wavs/LJ001-0017.wav"
#     feat = extract_sentence_features_with_cpp_csid(path)
#     print(json.dumps(feat, indent=2, ensure_ascii=False))
