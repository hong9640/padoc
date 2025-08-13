# app/main.py
# app 폴더의 메인 실행 파일

import os
import uvicorn
from fastapi import FastAPI, File, Form, Request, UploadFile, status
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from app.models.enums import RecordingTypeEnum
from app.schemas.base import ErrorResponse
from app.schemas.screening import ScreeningResponse
from app.schemas.features import AhFeatures, SentenceFeatures, ParkinsonPredictionResult

# .env 파일 로드
load_dotenv()


# Lifespan 컨텍스트 매니저 정의
@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 시작과 종료 시 처리할 로직"""
    print("--- FastAPI app startup: parkins prediction model loading... ---")
    yield
    print("--- FastAPI app shutdown. ---")

# FastAPI 앱 인스턴스 생성
app = FastAPI(lifespan=lifespan)

# --- 전역 예외 핸들러 --- 



# --- 미들웨어 설정 --- 

# CORS 미들웨어 설정
origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://i13a106.p.ssafy.io:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 실제 운영 환경에서는 origins 변수 사용 권장
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 라우터 등록 --- 





# 기본 루트 엔드포인트
@app.get("/")
def read_root():
    return {"message": "Prediction Server is running successfully!"}


@app.post(
    "/ah-voice-feature",
    response_model=ScreeningResponse,
    responses={
        400: {"model": ErrorResponse, "description": "잘못된 요청(ex: 잘못된 파일 형식, 빈 파일 등)"},
        500: {"model": ErrorResponse, "description": "서버 내부 오류"},
    },
)
async def analyze_voice(
    voice_file: UploadFile = File(..., description="분석할 음성 wav 파일"),
    recording_type: RecordingTypeEnum = Form(..., description="'a' 또는 문장 녹음 유형"),
):
    """
    클라이언트에서 음성 파일을 받아 AI 모델로 분석하고, 그 결과를 즉시 반환합니다.
    이 엔드포인트는 인증이 필요 없으며, 결과를 데이터베이스에 저장하지 않습니다.
    """
    analysis_result = await process_voice_for_screening(
        voice_file=voice_file,
        voice_type=recording_type,
    )

    return analysis_result

@app.post(
    "/screening",
    response_model=ScreeningResponse,
    responses={
        400: {"model": ErrorResponse, "description": "잘못된 요청(ex: 잘못된 파일 형식, 빈 파일 등)"},
        500: {"model": ErrorResponse, "description": "서버 내부 오류"},
    },
)
async def analyze_voice(
    voice_file: UploadFile = File(..., description="분석할 음성 wav 파일"),
    recording_type: RecordingTypeEnum = Form(..., description="'a' 또는 문장 녹음 유형"),
):
    """
    클라이언트에서 음성 파일을 받아 AI 모델로 분석하고, 그 결과를 즉시 반환합니다.
    이 엔드포인트는 인증이 필요 없으며, 결과를 데이터베이스에 저장하지 않습니다.
    """
    analysis_result = await process_voice_for_screening(
        voice_file=voice_file,
        voice_type=recording_type,
    )

    return analysis_result




# 이 파일을 직접 실행할 때를 위한 코드
if __name__ == "__main__":
    uvicorn.run("voice_analysis_server.main:app", host="0.0.0.0", port=os.getenv("APP_PORT"), reload=True)
