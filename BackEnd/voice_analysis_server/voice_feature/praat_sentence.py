import io
from typing import Dict, Any, Optional, List
import numpy as np
import parselmouth
import soundfile as sf
from parselmouth.praat import call
from scipy.signal import get_window

# Pydantic 모델 및 사용자 정의 예외를 import 합니다.
import padoc_common.exceptions as exceptions
from padoc_common.schemas.features import SentenceFeatures, SamplingData, DataPoint

# ========= 파라미터 (기존과 동일) =========
PITCH_FLOOR = 75
PITCH_CEIL = 600
LH_SPLIT_HZ = 4000.0
CPPS_FS_TARGET = 16000
CPPS_FRAME_LEN = 0.01
CPPS_HOP_LEN = 0.005
CPPS_EPS = 1e-12
LH_FRAME_LEN = 0.05
LH_HOP_LEN = 0.025
INTENSITY_MIN_DB = 100
INTENSITY_TIME_STEP = 0.025
PITCH_TIME_STEP = 0.0

# ========= 도우미 함수 (기존과 동일) =========
def _extract_mono(snd: parselmouth.Sound) -> parselmouth.Sound:
    """사운드 객체에서 단일 채널을 추출합니다."""
    if snd.n_channels == 2:
        return call(snd, "Extract one channel...", 1)
    return snd

def compute_cpp_numpy(snd: parselmouth.Sound, fmin: float = 60.0, fmax: float = 330.0) -> float:
    # ... (내부 로직은 변경 없음)
    snd = _extract_mono(snd)
    if snd.sampling_frequency != CPPS_FS_TARGET:
        snd = parselmouth.praat.call(snd, "Resample...", CPPS_FS_TARGET, 50)
    sr = int(snd.sampling_frequency)
    x = snd.values[0].astype(np.float64)
    n_frame = int(round(CPPS_FRAME_LEN * sr))
    n_hop = int(round(CPPS_HOP_LEN * sr))
    win = get_window("hamming", n_frame, fftbins=True)
    qmin = 1.0 / fmax
    qmax = 1.0 / fmin
    cpp_list = []
    i = 0
    while i + n_frame <= len(x):
        seg = x[i:i + n_frame] * win
        i += n_hop
        spec = np.fft.rfft(seg)
        mag = np.abs(spec) + CPPS_EPS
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

def compute_lh_ratio_series(snd: parselmouth.Sound) -> np.ndarray:
    # ... (내부 로직은 변경 없음)
    snd = _extract_mono(snd)
    sr = snd.sampling_frequency
    signal = snd.values[0]
    lh_db_list = []
    frame_n = int(round(LH_FRAME_LEN * sr))
    hop_n = int(round(LH_HOP_LEN * sr))
    if frame_n <= 0 or hop_n <= 0:
        return np.array([])
    for start in range(0, len(signal) - frame_n + 1, hop_n):
        frame = signal[start:start + frame_n]
        win = get_window("hamming", len(frame))
        x = frame * win
        spec = np.fft.rfft(x)
        mag2 = np.abs(spec) ** 2
        freqs = np.fft.rfftfreq(len(x), d=1.0 / sr)
        low_mask = freqs <= LH_SPLIT_HZ
        high_mask = freqs > LH_SPLIT_HZ
        low_e = float(np.sum(mag2[low_mask])) + CPPS_EPS
        high_e = float(np.sum(mag2[high_mask])) + CPPS_EPS
        lh_db = 10.0 * np.log10(low_e / high_e)
        lh_db_list.append(lh_db)
    return np.array(lh_db_list, dtype=float)

def estimate_csid_awan2016(cpp: float, lh_series_db: np.ndarray) -> float:
    # ... (내부 로직은 변경 없음)
    if lh_series_db.size == 0 or not np.isfinite(cpp):
        return float("nan")
    lh_mean = float(np.mean(lh_series_db))
    lh_sd = float(np.std(lh_series_db, ddof=1)) if lh_series_db.size > 1 else 0.0
    csid = 154.59 - (10.39 * cpp) - (1.08 * lh_mean) - (3.71 * lh_sd)
    return float(csid)


# ========= 메인 추출 함수 (수정됨) =========
async  def extract_sentence_features(voice_data: bytes) -> SentenceFeatures:
    """
    음성 데이터에서 CPPS, CSID 및 시계열 데이터를 추출하여 SentenceFeatures 모델로 반환합니다.

    Args:
        voice_data (bytes): WAV 형식의 음성 데이터 (바이트 스트림).

    Returns:
        SentenceFeatures: 추출된 특징들을 담은 Pydantic 모델 객체.
    
    Raises:
        exceptions.BackEndInternalError: 음성 특징 추출 중 오류가 발생할 경우.
    """
    try:
        samples, sampling_rate = sf.read(io.BytesIO(voice_data))
        snd = parselmouth.Sound(samples, sampling_rate)
        snd = _extract_mono(snd)

        # CPPS, L/H ratio, CSID 계산 (기존과 동일)
        cpp = compute_cpp_numpy(snd)
        lh_series = compute_lh_ratio_series(snd)
        csid = estimate_csid_awan2016(cpp, lh_series)

        # Intensity/Pitch 정보 추출 (기존과 동일)
        intensity = call(snd, "To Intensity...", INTENSITY_MIN_DB, INTENSITY_TIME_STEP, True)
        pitch = call(snd, "To Pitch...", PITCH_TIME_STEP, PITCH_FLOOR, PITCH_CEIL)
        
        times = intensity.xs()
        data_points: List[Dict[str, float]] = []
        for t in times:
            energy = intensity.get_value(t)
            frequency = pitch.get_value_at_time(t)
            energy_val = float(np.nan_to_num(energy))
            frequency_val = float(np.nan_to_num(frequency))
            data_points.append({"energy": energy_val, "frequency": frequency_val})

        # SentenceFeatures 모델 객체 생성을 위한 데이터 준비
        sampling_data = SamplingData(
            sampling_rate=float(snd.sampling_frequency),
            data_points=data_points  # Pydantic이 이 딕셔너리 리스트를 DataPoint 객체 리스트로 변환합니다.
        )
        
        # 준비된 데이터로 SentenceFeatures 모델 객체를 생성하여 반환
        return SentenceFeatures(
            cpp=cpp,
            csid=csid,
            sampling_data=sampling_data
        )

    except Exception as e:
        # 오류 발생 시 None을 반환하는 대신, 구체적인 예외를 발생시킵니다.
        raise exceptions.BackEndInternalError(f"문장 특징 추출 중 오류 발생: {e}")