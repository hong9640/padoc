import os, json
from typing import Dict, Any, Optional
import numpy as np
import parselmouth
from parselmouth.praat import call
from scipy.signal import get_window #  1. 새로운 import 추가

# ========= 파라미터 =========
PITCH_FLOOR = 75
PITCH_CEIL = 600
LH_SPLIT_HZ = 4000.0

# ========= 도우미 함수 =========
def _extract_mono(snd: parselmouth.Sound) -> parselmouth.Sound:
    if snd.n_channels == 2:
        return call(snd, "Extract one channel...", 1)
    return snd

# ✨ 2. 동료의 새로운 CPP 계산 함수 추가
def compute_cpp_numpy(file_path: str,
                      fmin=60.0, fmax=330.0,
                      fs_target=16000,
                      frame_len=0.01,
                      hop_len=0.005,
                      eps=1e-12) -> float:
    """
    순수 Python/Numpy로 CPPS(평균) 근사 계산.
    Praat의 불안정한 기능 대신 안정적인 계산을 보장합니다.
    """
    snd = parselmouth.Sound(file_path)
    if snd.n_channels > 1:
        snd = call(snd, "Extract one channel...", 1)

    if snd.sampling_frequency != fs_target:
        snd = parselmouth.praat.call(snd, "Resample...", fs_target, 50)
    
    sr = int(snd.sampling_frequency)
    x = snd.values[0].astype(np.float64)

    n_frame = int(round(frame_len * sr))
    n_hop   = int(round(hop_len * sr))
    win = get_window("hamming", n_frame, fftbins=True)

    qmin = 1.0 / fmax
    qmax = 1.0 / fmin

    cpp_list = []
    i = 0
    while i + n_frame <= len(x):
        seg = x[i:i+n_frame] * win
        i += n_hop

        spec = np.fft.rfft(seg)
        mag  = np.abs(spec) + eps
        log_mag = np.log(mag)
        cep = np.fft.irfft(log_mag)

        q = np.arange(len(cep)) / sr
        mask = (q >= qmin) & (q <= qmax)
        if not np.any(mask):
            continue

        y = cep[mask]
        xq = q[mask]
        coef = np.polyfit(xq, y, 1)
        trend = np.polyval(coef, xq)

        peak_val = np.max(y)
        peak_idx = np.argmax(y)
        trend_at_peak = trend[peak_idx]

        cpp = (peak_val - trend_at_peak) * 20 / np.log(10)
        cpp_list.append(cpp)

    return float(np.mean(cpp_list)) if cpp_list else float("nan")

# (기존의 불안정했던 _frame_times, _cpp_slice, compute_cpp_manual 함수는 모두 삭제했습니다.)

def compute_lh_ratio_series(snd: parselmouth.Sound) -> np.ndarray:
    """프레임별 L/H ratio(dB). 프레임 스펙트럼을 numpy FFT로 계산."""
    snd = _extract_mono(snd)
    sr = snd.sampling_frequency
    signal = snd.values[0]
    lh_db_list = []

    frame_len = 0.05
    hop_len = 0.025
    frame_n = int(round(frame_len * sr))
    hop_n   = int(round(hop_len * sr))

    if frame_n <= 0 or hop_n <= 0:
        return np.array([])

    for start in range(0, len(signal) - frame_n + 1, hop_n):
        frame = signal[start:start+frame_n]
        win = np.hamming(len(frame))
        x = frame * win
        spec = np.fft.rfft(x)
        mag2 = np.abs(spec) ** 2
        freqs = np.fft.rfftfreq(len(x), d=1.0/sr)
        low_mask = freqs <= LH_SPLIT_HZ
        high_mask = freqs > LH_SPLIT_HZ
        low_e = float(np.sum(mag2[low_mask])) + 1e-12
        high_e = float(np.sum(mag2[high_mask])) + 1e-12
        lh_db = 10.0 * np.log10(low_e / high_e)
        lh_db_list.append(lh_db)

    return np.array(lh_db_list, dtype=float)

def estimate_csid_awan2016(cpp: float, lh_series_db: np.ndarray) -> float:
    """Awan et al., 2016 (J Voice) 회귀식 기반 CSID 계산"""
    if lh_series_db.size == 0 or not np.isfinite(cpp):
        return float("nan")
    lh_mean = float(np.mean(lh_series_db))
    lh_sd = float(np.std(lh_series_db, ddof=1)) if lh_series_db.size > 1 else 0.0
    csid = 154.59 - (10.39 * cpp) - (1.08 * lh_mean) - (3.71 * lh_sd)
    return float(csid)


# ========= 메인 추출 함수 =========
def extract_sentence_features_with_cpp_csid(file_path: str) -> Optional[Dict[str, Any]]:
    try:
        if not os.path.exists(file_path):
            print(f"Error: file not found: {file_path}")
            return None

        # ----- CPP (안정적인 Numpy 방식으로 계산) -----
        #  3. 새로운 함수 호출로 교체 
        cpp = compute_cpp_numpy(file_path)

        # parselmouth 객체는 다른 분석을 위해 한 번만 로드
        snd = parselmouth.Sound(file_path)
        snd = _extract_mono(snd)

        # ----- 기존 지표들 (Jitter, Shimmer 등) -----
        point_process = call(snd, "To PointProcess (periodic, cc)", PITCH_FLOOR, PITCH_CEIL)

        jitter_local = call(point_process, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
        jitter_rap   = call(point_process, "Get jitter (rap)",   0, 0, 0.0001, 0.02, 1.3)
        jitter_ppq5  = call(point_process, "Get jitter (ppq5)",  0, 0, 0.0001, 0.02, 1.3)
        jitter_ddp   = call(point_process, "Get jitter (ddp)",   0, 0, 0.0001, 0.02, 1.3)

        shimmer_local = call([snd, point_process], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq3  = call([snd, point_process], "Get shimmer (apq3)",  0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq5  = call([snd, point_process], "Get shimmer (apq5)",  0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_apq11 = call([snd, point_process], "Get shimmer (apq11)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        shimmer_dda   = call([snd, point_process], "Get shimmer (dda)",   0, 0, 0.0001, 0.02, 1.3, 1.6)

        harmonicity = call(snd, "To Harmonicity (cc)", 0.01, PITCH_FLOOR, 0.1, 1.0)
        mid_time = (harmonicity.xmin + harmonicity.xmax) / 2
        hnr = call(harmonicity, "Get value at time", mid_time, "Linear")
        nhr = (10 ** (-hnr / 10)) if (hnr is not None and hnr > 0) else None

        # ----- L/H ratio 및 CSID 근사 -----
        lh_series = compute_lh_ratio_series(snd)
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
                "cpp": cpp,
                "csid": csid_val,
                "sampling_data": {
                    "sampling_rate": sampling_rate,
                    "data_points": [{"energy": mean_energy, "frequency": mean_frequency}]
                },
            }
        }

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        return None

# ========== 사용 예시 ==========
# if __name__ == "__main__":
#     path = "wavs/record_2.wav"
#     feat = extract_sentence_features_with_cpp_csid(path)
    
#     if feat:
#         print(json.dumps(feat, indent=2, ensure_ascii=False))
#     else:
#         print("Feature extraction failed.")