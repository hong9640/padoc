import io
import os
import librosa
import numpy as np
import tensorflow as tf

# Pydantic 모델 및 사용자 정의 예외 import
import app.exceptions as exceptions
from app.schemas.features import ParkinsonPredictionResult

# --- 상수 정의 (기존과 동일) ---
TARGET_SR = 48000
SEGMENT_DURATION_S = 1.0
REQUIRED_DURATION_S = 2.0
N_MELS = 256
IMAGE_SIZE = (224, 224)
MODEL_PATH = os.getenv("MODEL_PATH")


class ParkinsPredictionModel:
    """
    파킨슨병 예측 모델을 로드하고 예측을 수행하는 싱글턴 클래스 (성능 개선 버전).
    """
    _instance = None
    model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            try:
                print(f"파킨슨병 예측 모델을 로드합니다: {MODEL_PATH}")
                cls.model = tf.keras.models.load_model(MODEL_PATH)
                print("모델 로딩에 성공했습니다.")
            except (IOError, ImportError) as e:
                raise exceptions.BackEndInternalError(f"예측 모델({MODEL_PATH})을 불러오는 데 실패했습니다.") from e
        return cls._instance

    def preprocess_wav_for_prediction(self, voice_data: io.BytesIO) -> np.ndarray:
        """
        WAV 음성 데이터를 모델 입력용 텐서로 전처리합니다 (Matplotlib 미사용).
        """
        # 1. 오디오 데이터 로드
        signal, sr = librosa.load(voice_data, sr=TARGET_SR)

        # 2. 음성 길이 확인 및 패딩
        required_samples = int(sr * REQUIRED_DURATION_S)
        if len(signal) < required_samples:
            print(f"INFO: 음성 길이가 {REQUIRED_DURATION_S}초 미만이라 패딩 처리합니다.")
            signal = np.pad(signal, (0, required_samples - len(signal)), 'constant')

        # 3. 음성 중앙에서 1초 구간 추출
        start_sample = int(len(signal) / 2) - int(sr * SEGMENT_DURATION_S / 2)
        end_sample = start_sample + int(sr * SEGMENT_DURATION_S)
        segment = signal[start_sample:end_sample]

        # 4. 멜 스펙트로그램 생성 (Numpy 배열)
        melspec = librosa.feature.melspec(y=segment, sr=sr, n_mels=N_MELS)
        melspec_db = librosa.power_to_db(melspec, ref=np.max)

        # 5. 스펙트로그램 배열을 이미지 배열로 변환 (0~1 정규화)
        norm_spec = (melspec_db - melspec_db.min()) / (melspec_db.max() - melspec_db.min() + 1e-6)
        
        # 6. 3채널 RGB 이미지로 변환 (회색조 스펙트로그램을 3번 복제)
        spec_img = np.stack([norm_spec] * 3, axis=-1)

        # 7. 이미지 리사이즈 및 모델 입력 형태로 변환
        img_resized = tf.image.resize(spec_img, IMAGE_SIZE)
        img_array = tf.keras.preprocessing.image.img_to_array(img_resized)
        
        # 8. 모델 입력에 맞게 배치 차원 추가 (1, 224, 224, 3)
        return np.expand_dims(img_array, axis=0)


    def predict_parkinsons_from_file(self, voice_data: io.BytesIO) -> ParkinsonPredictionResult:
        """
        WAV 음성 데이터(Bytes)를 입력받아 파킨슨병 확률을 예측하고 Pydantic 모델로 반환합니다.
        """
        try:
            # 1. 음성 데이터 전처리
            input_tensor = self.preprocess_wav_for_prediction(voice_data)

            # 2. 모델 예측
            probability = self.model.predict(input_tensor)
            ai_score = int(probability[0][0] * 100)
            
            # 3. Pydantic 모델 객체를 생성하여 반환
            return ParkinsonPredictionResult(ai_score=ai_score)

        except Exception as e:
            raise exceptions.BackEndInternalError(f"파킨슨병 예측 중 오류 발생: {e}") from e