# 1. Builder Stage: 의존성을 설치하고 빌드하는 단계
# 'AS' 대소문자를 맞춰 경고를 제거합니다.
FROM python:3.11-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    libsndfile1 \
    ffmpeg \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 'key=value' 형식으로 수정하여 경고를 제거합니다.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --upgrade pip
RUN pip install "setuptools<58"

# ✅ 최적화 1: requirements.txt를 먼저 복사하여 의존성 설치를 캐시합니다.
# 이 파일이 변경되지 않으면, 다음 빌드부터 이 레이어는 캐시를 사용해 즉시 완료됩니다.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# 2. Final Stage: 실제 애플리케이션을 실행하는 단계
FROM python:3.11-slim

# 시스템 라이브러리 복사
COPY --from=builder /usr/lib/x86_64-linux-gnu/ /usr/lib/x86_64-linux-gnu/
COPY --from=builder /usr/bin/ffmpeg /usr/bin/ffmpeg

RUN addgroup --system app && adduser --system --group app
WORKDIR /home/app

# ✅ 최적화 2: 소스 코드보다 'site-packages'(설치된 라이브러리)를 먼저 복사합니다.
# 의존성은 잘 바뀌지 않으므로 캐시될 확률이 높습니다.
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages



RUN chown -R app:app /home/app
USER app

CMD ["python", "-m", "uvicorn", "voice_analysis_server.main:app", "--host", "0.0.0.0", "--port", "8001"]