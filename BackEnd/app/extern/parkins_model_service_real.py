import io
import os
import librosa
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf

from PIL import Image
from sklearn.metrics import classification_report, confusion_matrix, roc_curve, auc, ConfusionMatrixDisplay, accuracy_score
from tqdm import tqdm # 진행 상황을 시각적으로 보여주는 라이브러리

# --------------------------------------------------------------
# 1. 모델 불러오기
# --------------------------------------------------------------
# 저장된 모델 파일(.h5)이 코드와 같은 폴더에 있어야 합니다.
try:
    model = tf.keras.models.load_model('./savemodel_101_all_Dense_32.h5')
    print("모델을 성공적으로 불러왔습니다.")
except Exception as e:
    print(f"모델 로딩 중 오류가 발생했습니다: {e}")
    # 모델 파일이 없으면 코드를 중단합니다.
    exit()

# --------------------------------------------------------------
# 2. 전처리 함수 정의 (노트북의 로직과 동일)
# --------------------------------------------------------------
def preprocess_wav_for_prediction(voice_data):
    """
    하나의 WAV 파일을 불러와 모델 예측에 사용할 수 있는 형태로 전처리합니다.
    (멜 스펙트로그램 이미지 변환 -> 리사이징 -> 정규화)
    """
    try:
        # 1. 음성 파일 로드 (샘플링 레이트 48000Hz로 고정)
        # original_sr = librosa.get_samplerate(voice_data)
        original_sr = 48000
        signal, sr = librosa.load(voice_data, sr=original_sr)

        # 2. 음성 신호에서 1초 구간 추출 (1.5초 ~ 2.5초)
        
        # 최소 2.5초(120000 샘플) 길이인지 확인
        required_length = int(sr * 2.5)
        if len(signal) < required_length:
            print(f"INFO: 음성 파일 '{voice_data}'의 길이가 2.5초 미만이라 패딩을 추가합니다.")
            # 길이가 짧으면 0으로 채워 2.5초를 만듭니다 (Zero Padding)
            signal = np.pad(signal, (0, required_length - len(signal)), 'constant')
            
        # 1.5초(72000)부터 2.5초(120000)까지의 1초 구간 추출
        segment = signal[int(sr) : int(sr * 2)]
        # segment = signal[int(len(signal) / 2) - original_sr // 2: int(len(signal) / 2) + original_sr // 2]

        # 3. 멜 스펙트로그램 생성
        melspec = librosa.feature.melspectrogram(y=segment, sr=sr, n_mels=256)
        
        # 4. 스펙트로그램을 데시벨(dB) 단위로 변환
        melspec_db = librosa.power_to_db(melspec, ref=np.max)

        # 5. 스펙트로그램을 이미지로 변환 (메모리 내에서 처리)
        fig, ax = plt.subplots()
        ax.axes.get_xaxis().set_visible(False)
        ax.axes.get_yaxis().set_visible(False)
        librosa.display.specshow(melspec_db, sr=sr, x_axis='time', y_axis='mel', ax=ax)
        plt.axis('off')
        plt.margins(0)
        
        # 이미지를 파일로 저장하지 않고 메모리 버퍼에 저장
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
        # plt.show()
        plt.close(fig)
        buf.seek(0)

        # 6. 이미지 로드, RGB 변환 및 리사이징 (224x224)
        img = Image.open(buf).convert('RGB')
        img = img.resize((224, 224))
        
        # 7. 이미지를 NumPy 배열로 변환 및 정규화
        img_array = tf.keras.preprocessing.image.img_to_array(img)
        img_array = img_array / 255.0

        # 8. 모델 입력에 맞게 차원 추가 (batch 차원)
        # img_array = np.expand_dims(img_array, axis=0) # (1, 224, 224, 3) 형태로 변환

        return img_array

    except Exception as e:
        print(f"파일 처리 중 오류 발생: {e}")
        return None

# --------------------------------------------------------------
# ★★★ 실제 IoT 서비스를 위한 단일 파일 예측 함수 (추천) ★★★
# --------------------------------------------------------------
def predict_parkinsons_from_single_file(voice_data):
    """
    하나의 WAV 파일 경로를 입력받아 파킨슨병 확률을 예측하고 반환합니다.

    Args:
        voice_data (str): 분석할 음성 파일의 경로

    Returns:
        float: 파킨슨병으로 예측될 확률 (0.0 ~ 1.0 사이의 값)
        None: 파일 처리 중 오류 발생 시
    """
    # 1. 음성 파일을 전처리하여 모델 입력 형태로 변환
    processed_image = preprocess_wav_for_prediction(voice_data)

    if processed_image is None:
        print(f"오류: '{voice_data}' 파일 전처리에 실패했습니다.")
        return None

    # 2. 모델 예측을 위해 배치(batch) 차원 추가
    #    모델은 (개수, 높이, 너비, 채널) 형태의 입력을 기대하므로
    #    (224, 224, 3) -> (1, 224, 224, 3) 형태로 변환해야 합니다.
    input_tensor = np.expand_dims(processed_image, axis=0)

    # 3. 모델 예측 수행
    probability = model.predict(input_tensor)

    # 4. 결과 반환 (결과는 [[확률]] 형태로 나오므로 값만 추출)
    return probability[0][0]

# --- 함수 사용 예시 ---
# 위에서 생성한 테스트 파일 중 하나로 예측을 수행해봅니다.
# test_file_path_for_single_prediction = 'wavs/record.wav' 

# IoT 기기에서 음성 파일이 저장되었다고 가정하고, 그 파일 경로를 함수에 전달합니다.
predicted_probability = predict_parkinsons_from_single_file(test_file_path_for_single_prediction)

if predicted_probability is not None:
    print(f"\n--- 단일 파일 예측 결과 ---")
    print(f"파일: '{test_file_path_for_single_prediction}'")
    print(f"파킨슨병 확률: {predicted_probability * 100:.2f}%")

    # 확률을 기반으로 최종 진단 결정 (예: 50% 기준)
    if predicted_probability > 0.5:
        print("진단: 파킨슨병일 가능성이 있습니다.")
    else:
        print("진단: 정상일 가능성이 높습니다.")

# --------------------------------------------------------------
# 4. 모델 예측 및 성능 평가
# --------------------------------------------------------------
# 전체 테스트 데이터에 대해 한 번에 예측 수행
# probabilities = model.predict(X_test)
# # Sigmoid 출력이므로 0.5를 기준으로 0 또는 1로 변환
# predictions = (probabilities > 0.5).astype(int).flatten()
