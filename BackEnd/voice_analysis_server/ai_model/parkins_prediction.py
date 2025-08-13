import io
import os
import librosa
import numpy as np
import tensorflow as tf
from PIL import Image
import matplotlib.pyplot as plt

# --- 상수 정의 ---
TARGET_SR = 48000  # 오디오 샘플링 레이트
SEGMENT_DURATION_S = 1.0  # 분석에 사용할 음성 구간 길이 (초)
REQUIRED_DURATION_S = 2.0  # 최소 요구 음성 길이 (초)
N_MELS = 256  # 멜 스펙트로그램 주파수 해상도
IMAGE_SIZE = (224, 224)  # 모델 입력 이미지 크기
MODEL_PATH = os.getenv("MODEL_PATH")

class ParkinsPredictionModel:
    """
    파킨슨병 예측 모델을 로드하고 예측을 수행하는 싱글턴 클래스.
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
                print(f"모델 로딩 중 오류가 발생했습니다: {e}")
                raise RuntimeError("예측 모델을 불러오는 데 실패했습니다.") from e
        return cls._instance

    def _create_spectrogram_image(self, signal, sr):
        """오디오 신호로부터 멜 스펙트로그램 이미지를 생성합니다."""
        melspec = librosa.feature.melspec(y=signal, sr=sr, n_mels=N_MELS)
        melspec_db = librosa.power_to_db(melspec, ref=np.max)

        # 시각적 요소를 제외하고 스펙트로그램 데이터만 이미지로 변환
        fig, ax = plt.subplots()
        ax.axes.get_xaxis().set_visible(False)
        ax.axes.get_yaxis().set_visible(False)
        librosa.display.specshow(melspec_db, sr=sr, ax=ax)
        plt.axis('off')
        plt.margins(0)

        # 이미지를 메모리 버퍼에 저장
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
        plt.close(fig)
        buf.seek(0)
        return buf

    def preprocess_wav_for_prediction(self, voice_data: io.BytesIO):
        """
        WAV 음성 데이터(Bytes)를 모델 입력용 텐서로 전처리합니다.
        (오디오 로드 -> 음성 구간 추출 -> 스펙트로그램 변환 -> 정규화)
        """
        try:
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

            # 4. 스펙트로그램 이미지 생성
            image_buffer = self._create_spectrogram_image(segment, sr)

            # 5. 이미지 리사이즈 및 정규화
            img = Image.open(image_buffer).convert('RGB')
            img = img.resize(IMAGE_SIZE)
            img_array = tf.keras.preprocessing.image.img_to_array(img)
            img_array /= 255.0

            # 6. 모델 입력에 맞게 배치 차원 추가 (1, 224, 224, 3)
            return np.expand_dims(img_array, axis=0)

        except Exception as e:
            print(f"음성 파일 전처리 중 오류가 발생했습니다: {e}")
            return None

    def predict_parkinsons_from_file(self, voice_data: io.BytesIO) -> int | None:
        """
        WAV 음성 데이터(Bytes)를 입력받아 파킨슨병 확률을 예측합니다.

        Args:
            voice_data (io.BytesIO): 분석할 음성 데이터의 바이너리 스트림.

        Returns:
            int: 파킨슨병 확률 (0-100).
            None: 처리 중 오류 발생 시.
        """
        # 1. 음성 데이터 전처리
        input_tensor = self.preprocess_wav_for_prediction(voice_data)
        if input_tensor is None:
            print("오류: 음성 데이터 전처리에 실패했습니다.")
            return None

        # 2. 모델 예측
        probability = self.model.predict(input_tensor)

        # 3. 결과 반환 (확률을 0-100 정수형으로 변환)
        return int(probability[0][0] * 100)