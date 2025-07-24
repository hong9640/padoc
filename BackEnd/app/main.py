# main.py

from contextlib import asynccontextmanager # <-- 새로 추가!
from fastapi import FastAPI, Depends
from sqlmodel import Session
from db import create_db_and_tables, get_session
from .routers import auth, screening, training, users, users_connections

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. 애플리케이션 시작(Startup) 시 실행될 코드 (yield 이전)
    print("애플리케이션 시작: 데이터베이스 및 테이블 생성 시도...")
    create_db_and_tables() # 기존 on_startup 로직
    print("데이터베이스 및 테이블 생성 완료.")
    yield
    print("애플리케이션 종료: 클린업 작업 수행...")

app = FastAPI(
    lifespan=lifespan,
    title="Parkinson's Disease Voice Analysis API",
    description="파킨슨병 음성 분석 및 환자-의사 관리 시스템 API",
    version="1.0.0",
)

# Include routers
app.include_router(auth.router)
app.include_router(screening.router)
app.include_router(training.router)
app.include_router(users.router)
app.include_router(users_connections.router)

# --- DB 세션을 사용하는 라우트 (이 부분은 동일) ---
@app.get("/")
def read_root(session: Session = Depends(get_session)):
    return {"message": "Hello FastAPI with SQLModel and Lifespan!", "db_session_status": "OK"}