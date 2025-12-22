# PaDoc (Parkinson's Doctor)

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![FastAPI](https://img.shields.io/badge/FastAPI-Async-009688?logo=fastapi)](https://fastapi.tiangolo.com/) [![TensorFlow](https://img.shields.io/badge/TensorFlow-2.12-FF6F00?logo=tensorflow)](https://www.tensorflow.org/) [![Docker](https://img.shields.io/badge/Docker_Compose-24.0-2496ED?logo=docker)](https://www.docker.com/) [![Librosa](https://img.shields.io/badge/Librosa-0.10-E95420)](https://librosa.org/doc/latest/index.html) [![Praat](https://img.shields.io/badge/Praat-Algorithm-blue)](https://www.fon.hum.uva.nl/praat/)

> 사용자의 음성 데이터를 분석하여 파킨슨병 가능성을 조기에 진단하고, 병원 방문을 권유하는 헬스케어 보조 플랫폼
PaDoc은 음성 신호 처리와 AI 기술을 결합하여 파킨슨병의 주요 증상 중 하나인 음성 장애(Vocal Biomarker)를 포착합니다. FastAPI 기반의 비동기 API 서버를 통해 대용량 음성 데이터를 효율적으로 처리하고, TensorFlow/Keras로 학습된 진단 모델을 서빙하여 사용자에게 실시간 분석 결과를 제공합니다.

## ✨ Key Features

이 프로젝트에서 저는 백엔드 시스템 설계와 핵심 음성 분석 기술 구현을 주도했습니다.

### 1. 고성능 비동기 API 서버 구축
- **FastAPI(Async):** 전체 API를 비동기 방식으로 설계하여 Non-blocking I/O를 통해 높은 동시성 처리 능력을 확보했습니다.
- **I/O 최적화:** 대용량 음성 파일 업로드 및 S3 연동 과정에서 발생하는 I/O 병목 현상을 최소화하여 빠른 응답 속도를 보장합니다.

### 2. Praat 기반 정밀 음성 분석
- 음성 분석 전문 도구인 **Praat**의 분석 엔진을 Python 백엔드 환경에 통합하여, Jitter·Shimmer·HNR 등 언어 재활의 핵심 바이오마커를 자동으로 추출하는 파이프라인을 구축했습니다.
- 외부 의존성 없이 서버 내부에서 음향학적 특징을 정량화하여 객관적인 진단 지표를 제공합니다.

### 3. AI 모델 서빙 및 백엔드 통합
- **전처리 파이프라인 통합:** **Librosa** 기반의 전처리 로직(Mel-spectrogram 변환 등)을 백엔드 서비스 파이프라인에 통합하여, 업로드된 음성 데이터가 AI 모델의 입력 규격에 맞게 자동 변환되도록 구현했습니다.
- **인메모리 기반 실시간 추론:** TensorFlow/Keras로 학습된 파킨슨병 진단 모델(`.h5`)을 API 서버 메모리에 사전 로드하여, I/O 지연 없는 **실시간 추론** 아키텍처를 설계했습니다.
- **비즈니스 로직 결합:** AI 모델의 추론 결과를 백엔드 비즈니스 로직(환자 데이터 관리, 진단 리포트 생성)과 안정적으로 결합하여 일관된 사용자 경험을 제공합니다.


## 📂 Repository Structure

```
.
├── BackEnd/              # FastAPI 기반 백엔드 서버 (음성 분석, AI 모델 서빙)
├── FrontEnd/             # React 기반 프론트엔드 애플리케이션
├── AI_Model/             # 파킨슨병 진단 모델 학습 리소스 (Jupyter Notebook 등)
├── docker/               # 📂 [Local Setup Required] Docker 실행 환경 구성
│   ├── model/            # 🧠 [Manual Setup] 다운로드한 .h5 파일을 여기에 넣으세요.
│   └── secure/           # 🔑 [Manual Setup] .env 파일을 여기에 넣으세요.
├── docker-compose.yml    # Docker Compose를 이용한 전체 서비스 실행 환경 설정
└── README.md             # 프로젝트 개요 및 사용법 안내 문서
```

## 🚀 Getting Started (Local)

Docker Compose를 사용하여 로컬 환경에서 PaDoc 전체 서비스를 손쉽게 실행할 수 있습니다.

### Prerequisites

- **Docker & Docker Compose**
- **AI Model File (.h5)**
  - ⚠️ 본 프로젝트는 대용량 AI 모델 파일을 저장소에 포함하고 있지 않습니다.
  - [📥 **AI 모델 다운로드 (Google Drive)**](https://drive.google.com/uc?export=download&id=1Jpbb29JgFvntF6W_ZydZ1R-siMZi4uZ9) 버튼을 눌러 다운로드한 후, 반드시 `docker/model/` 폴더 내에 위치시켜 주세요.

### Step 1: Create Directory Structure

로컬 실행에 필요한 `docker/model` 및 `docker/secure` 디렉토리를 생성합니다.

```sh
mkdir -p docker/model docker/secure
```

### Step 2: Environment Variable Setup

`docker/secure/` 디렉토리 내에 `.env` 파일을 생성하고, 서비스 운영에 필요한 환경 변수를 설정합니다. `docker-compose.yml`이 이 파일을 참조하여 컨테이너 환경을 구성합니다.

```bash
# docker/secure/.env

# [Project Path] Docker Compose가 참조하는 호스트 경로 (로컬은 현재 위치 .)
BASE_DIR=.

# [AI Model Path] 컨테이너 내부에서 인식하는 모델 경로 (수정 금지!)
# Docker Volume 마운트를 통해 내부에서는 /resource 경로로 인식됩니다.
MODEL_PATH="/resource/savemodel_101_all_Dense_32.h5"

# [Database] 로컬 Docker 네트워크 내 호스트 이름 사용
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=padoc-db  # docker-compose.yml에 정의된 DB 서비스 이름
DB_NAME=padoc
DB_PORT=3306

# [AWS S3] Voice Data Storage
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_S3_BUCKET_NAME=your_s3_bucket_name
AWS_REGION=ap-northeast-2

# [Security] JWT Secret Key
JWT_SECRET_KEY=your_super_secret_key
JWT_ALGORITHM=HS256

# [Service Ports]
MAIN_SERV_PORT=8001
VOICE_ANALYSIS_SERV_PORT=8002
FRONT_END_SERV_PORT=3000
```

- **API Server:** `http://localhost:8000`
- **API Docs (Swagger UI):** `http://localhost/api/docs`