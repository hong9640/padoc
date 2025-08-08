import parselmouth
from parselmouth.praat import call
import numpy as np

def extract_sentence_features(voice_data):
    """
    음성 데이터에서 문장 레벨의 주요 특징들을 추출하여 딕셔너리 형태로 반환합니다.
    """
    try:
        snd = parselmouth.Sound(voice_data)

        # ================== 수정된 부분 시작 ==================
        # 1. Sound 객체에서 Spectrum 객체를 먼저 생성합니다.
        spectrum = call(snd, "To Spectrum...", True) # Fast Fourier Transform

        # 2. 생성된 Spectrum 객체에서 Cepstrum 객체를 만듭니다.
        ceps = call(spectrum, "To Cepstrum (slice)", 0.0, False)
        # ================== 수정된 부분 끝 ====================

        cpp = call(ceps, "Get maximum", 0.0, "Cepstrum", "Parabolic")
        cpp = np.nan_to_num(cpp)

        # ... (이하 CSID, Sampling Rate, data_points 추출 코드는 동일) ...
        csid = call(snd, "Get CSID", 0.01, 75, 0.1)
        csid = np.nan_to_num(csid)

        sampling_rate = snd.sampling_frequency
        data_points = []
        intensity = call(snd, "To Intensity...", 100, 0.0, True)
        pitch = call(snd, "To Pitch...", 0.0, 75, 500)

        for t in np.arange(snd.xmin, snd.xmax, 0.01):
            energy_val = call(intensity, "Get value at time", t, "Linear")
            frequency_val = call(pitch, "Get value at time", t, "Hertz", "Linear")
            data_points.append({
                "energy": np.nan_to_num(energy_val),
                "frequency": np.nan_to_num(frequency_val)
            })

        result = {
            "sentence_features": {
                "cpp": cpp,
                "csid": csid,
                "sampling_data": {
                    "sampling_rate": sampling_rate,
                    "data_points": data_points
                }
            }
        }
        return result

    except Exception as e:
        import traceback
        print("="*30)
        print("### Praat 분석 함수 내부 에러 발생 ###")
        traceback.print_exc()
        print("="*30)
        return None