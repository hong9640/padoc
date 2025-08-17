import sys
import io
import librosa
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from PIL import Image
from pathlib import Path

# 모델 경로 (상대/절대경로 주의!)
# MODEL_PATH = 'C:/Users/SSAFY/_dev/S13P11A106/AIot/padoc/src/ai/savemodel_101_all_Dense_32.h5'
MODEL_PATH = Path.home() / "padoc" / "ai" / "savemodel_101_all_Dense_32.h5"

def preprocess_wav_for_prediction(wav_path):
    try:
        sr = 48000
        signal, sr = librosa.load(wav_path, sr=sr)

        required_length = int(sr * 1.5)
        if len(signal) < required_length:
            signal = np.pad(signal, (0, required_length - len(signal)), 'constant')

        segment = signal[int(sr):int(sr * 2)]

        melspec = librosa.feature.melspectrogram(y=segment, sr=sr, n_mels=256)
        melspec_db = librosa.power_to_db(melspec, ref=np.max)

        fig, ax = plt.subplots()
        ax.axes.get_xaxis().set_visible(False)
        ax.axes.get_yaxis().set_visible(False)
        plt.axis('off')
        plt.margins(0)
        # librosa.display.specshow(melspec_db, sr=sr, x_axis='time', y_axis='mel', ax=ax) # 만약 오류 나면 제거
        plt.imshow(melspec_db, aspect='auto', origin='lower') # 대체 표시
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
        plt.close(fig)
        buf.seek(0)

        img = Image.open(buf).convert('RGB')
        img = img.resize((224, 224))
        img_array = tf.keras.preprocessing.image.img_to_array(img) / 255.0

        return np.expand_dims(img_array, axis=0)  # (1, 224, 224, 3)

    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return None

def main():
    if len(sys.argv) != 2:
        print("Usage: python voice_predict.py [wav_file_path]", file=sys.stderr)
        sys.exit(1)
    wav_path = sys.argv[1]

    try:
        model = tf.keras.models.load_model(str(MODEL_PATH))
    except Exception as e:
        print(f"ERROR: 모델 로딩 실패: {e}", file=sys.stderr)
        sys.exit(2)

    x = preprocess_wav_for_prediction(wav_path)
    if x is None:
        print(f"ERROR: 입력 파일 전처리 실패", file=sys.stderr)
        sys.exit(3)

    # 예측
    pred = model.predict(x)
    prob = float(pred[0][0])   # 예: sigmoid 이진분류 기준
    result = int(prob > 0.5)   # 0: HC, 1: PD

    # 결과 출력: Qt에서 stdout으로 읽을 수 있음
    # print(f"{result},{prob:.6f}")   # 예: 1,0.876543
    # print(f"{prob:.3f * 100}%")
    print(result)

if __name__ == "__main__":
    main()
