# 1. Builder Stage: 의존성을 설치하고 빌드하는 단계
FROM python:3.11-slim as builder

# 시스템 패키지 업데이트 및 praat, librosa에 필요한 라이브러리 설치
# parselmouth가 내부적으로 praat을 사용하므로 관련 의존성을 설치합니다.
# librosa는 ffmpeg, sox 등의 오디오 처리 라이브러리에 의존할 수 있습니다.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsndfile1 \
    ffmpeg \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 파이썬 환경변수 설정
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# pip 업그레이드
RUN pip install --upgrade pip

# requirements.txt를 먼저 복사하여 의존성 설치 단계를 캐시합니다.
# voice_analysis_server의 requirements.txt는 별도로 관리될 수 있습니다.
# 여기서는 BackEnd/requirements.txt를 사용한다고 가정합니다.
# 실제로는 voice_analysis_server/requirements.txt를 사용하는 것이 더 적절할 수 있습니다.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# 2. Final Stage: 실제 애플리케이션을 실행하는 단계
FROM python:3.11-slim

# Builder 스테이지에서 설치한 praat, librosa 의존성 라이브러리를 복사합니다.
COPY --from=builder /usr/lib/x86_64-linux-gnu/libsndfile.so.1 /usr/lib/x86_64-linux-gnu/libsndfile.so.1
COPY --from=builder /usr/bin/ffmpeg /usr/bin/ffmpeg
COPY --from=builder /usr/lib/x86_64-linux-gnu/libsm.so.6 /usr/lib/x86_64-linux-gnu/libsm.so.6
COPY --from=builder /usr/lib/x86_64-linux-gnu/libxext.so.6 /usr/lib/x86_64-linux-gnu/libxext.so.6


# 보안을 위해 non-root 유저 생성
RUN addgroup --system app && adduser --system --group app

WORKDIR /home/app

# Builder 스테이지에서 설치한 파이썬 패키지들을 복사합니다.
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

# 소스 코드를 복사합니다.
# voice_analysis_server 디렉토리만 복사합니다.
COPY . .

# 파일 소유권을 app 유저에게 부여
RUN chown -R app:app /home/app

# app 유저로 전환
USER app

# 컨테이너 실행 시 FastAPI 애플리케이션을 실행합니다.
# voice_analysis_server.main:app -> voice_analysis_server/main.py 파일의 app 객체를 의미합니다.
CMD ["python", "-m", "uvicorn", "voice_analysis_server.main:app", "--host", "0.0.0.0", "--port", "8001"]