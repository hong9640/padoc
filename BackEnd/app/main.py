# app/main.py
# app 폴더의 메인 실행 파일

import uvicorn
from fastapi import FastAPI
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware # 1. CORSMiddleware를 임포트합니다.


# .env 파일 로드
load_dotenv()

# ======================================================================
# 중요: 다른 어떤 코드보다 먼저 models 패키지를 임포트합니다.
# 이 한 줄이 app/models/__init__.py 파일의 모든 코드를 실행시킵니다.
# main.py가 app 폴더 안에 있으므로 상대 경로(.)를 사용합니다.
# ======================================================================


# 이제 다른 모듈들을 상대 경로로 안전하게 임포트합니다.
from app.db import create_db_and_tables
from app.routers import auth, users

# Lifespan 컨텍스트 매니저 정의
@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 시작과 종료 시 처리할 로직"""
    print("--- FastAPI app startup: creating DB tables... ---")
    await create_db_and_tables()
    yield
    print("--- FastAPI app shutdown. ---")

# FastAPI 앱 인스턴스 생성
app = FastAPI(lifespan=lifespan)

# 2. 허용할 출처 목록을 정의합니다.
#    Swagger UI, 프론트엔드 개발 서버, 배포된 도메인 등을 추가해야 합니다.
origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://i13a106.p.ssafy.io:8080", # 예시: 실제 서비스 도메인
    # 필요한 다른 출처들을 여기에 추가
]

# 3. CORS 미들웨어를 앱에 추가합니다.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # origins 목록에 있는 출처의 요청을 허용
    allow_credentials=True,      # 쿠키를 포함한 요청을 허용
    allow_methods=["*"],         # 모든 HTTP 메서드 허용 (GET, POST, OPTIONS 등)
    allow_headers=["*"],         # 모든 HTTP 헤더 허용
)

# 라우터 등록
app.include_router(auth.router)
app.include_router(users.router)

# 기본 루트 엔드포인트
@app.get("/")
def read_root():
    return {"message": "Server is running successfully!"}

# 이 파일을 직접 실행할 때를 위한 코드 (선택 사항)
# 프로젝트 루트에서 uvicorn app.main:app --reload 로 실행하는 것이 일반적입니다.
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)