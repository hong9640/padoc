# app/main.py

from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
# from sqlmodel import Session # <-- 이 줄은 제거하거나 주석 처리
from sqlalchemy.ext.asyncio import AsyncSession # <-- 이 줄을 추가합니다.

from .db import create_db_and_tables, get_session
from .routers import auth, screening, training, users, users_connections
from .models import users as models_users, doctors, voice_informations, doctor_notes, calendar_events, user_doctor_access, doctor_license_data

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("애플리케이션 시작: 데이터베이스 및 테이블 생성 시도...")
    # ↓↓↓↓↓ 이 줄을 'await'를 붙여서 다시 수정합니다! ↓↓↓↓↓
    await create_db_and_tables() # <-- 이 줄을 이렇게 변경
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

# --- DB 세션을 사용하는 라우트 (AsyncSession 사용) ---
@app.get("/")
# ↓↓↓↓↓ 세션 타입도 AsyncSession으로 변경해야 합니다! ↓↓↓↓↓
def read_root(session: AsyncSession = Depends(get_session)): # <-- 이 줄을 이렇게 변경
    return {"message": "Hello FastAPI with SQLModel and Lifespan!", "db_session_status": "OK"}