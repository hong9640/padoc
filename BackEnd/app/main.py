# main.py

from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from sqlmodel import Session, select

# db.py에서 필요한 함수와 엔진을 임포트합니다.
from app.db import create_db_and_tables, get_session, engine 

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    애플리케이션 시작 및 종료 시 실행될 로직을 정의합니다.
    """
    print("Application starting up...")
    create_db_and_tables() 
    yield
    print("Application shutting down...")

# FastAPI 애플리케이션 인스턴스 생성 시 lifespan 적용
app = FastAPI(lifespan=lifespan, title="Parkinson's Project API")

# --- 기본 라우트 (테스트용) ---
@app.get("/")
async def read_root():
    return {"message": "Welcome to Parkinson's Project API!"}

# --- DB 연결 테스트 라우트 (선택 사항) ---
@app.get("/db-test")
async def db_test(session: Session = Depends(get_session)):
    try:
 
        return {"message": "Database connection successful!"} 
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database connection failed: {e}"
        )
