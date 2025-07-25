# app/db.py

import json
from sqlmodel import SQLModel, Session # Session은 이제 AsyncSession으로 대체됩니다.
from typing import Generator, AsyncGenerator
import os
from typing_extensions import Annotated
from fastapi import Depends
from pathlib import Path
# sqlmodel의 create_engine 대신 sqlalchemy.ext.asyncio의 create_async_engine을 명시적으로 임포트합니다.
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine # <-- 이 줄 변경

# --- 데이터베이스 접속 정보 설정 ---
# 현재 파일(db.py)의 위치를 기준으로 BackEnd 디렉토리 경로를 찾습니다.
# __file__ -> .../BackEnd/app/db.py
# .parent -> .../BackEnd/app
# .parent.parent -> .../BackEnd
BACKEND_DIR = Path(__file__).resolve().parent.parent
DB_ACCESS_FILE = BACKEND_DIR / "db_access.json"

# JSON 파일에서 데이터베이스 접속 정보를 읽어옵니다.
with open(DB_ACCESS_FILE, "r", encoding="utf-8") as f:
    db_config = json.load(f)

# 데이터베이스 URL을 동적으로 생성합니다.
DATABASE_URL = f"postgresql+asyncpg://{db_config['db_user']}:{db_config['db_password']}@localhost:5432/{db_config['db_name']}"

print(f"DEBUG: Connecting to DATABASE_URL: {DATABASE_URL}")
print(f"DEBUG: Length of DATABASE_URL: {len(DATABASE_URL)}")
print(f"DEBUG: Bytes representation of DATABASE_URL: {DATABASE_URL.encode('utf-8', errors='backslashreplace')}")

# SQLModel 비동기 엔진 생성
# sqlmodel.create_engine 대신 sqlalchemy.ext.asyncio.create_async_engine을 사용합니다.
async_engine = create_async_engine(DATABASE_URL, echo=True, pool_pre_ping=True) # <-- 이 줄 변경

# 비동기 세션 팩토리 생성
AsyncSessionLocal = async_sessionmaker(async_engine, expire_on_commit=False, class_=AsyncSession)

# 모든 SQLModel 테이블을 비동기적으로 생성하는 함수
async def create_db_and_tables():
    print("애플리케이션 시작: 데이터베이스 및 테이블 생성 시도...")
    # async_engine.begin()은 AsyncConnection을 반환하며, 이는 async with를 지원합니다.
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all) # 동기 함수 호출 시 run_sync 사용
    print("데이터베이스 테이블 생성 완료.")

# FastAPI 의존성 주입을 위한 비동기 DB 세션 생성기
async def get_session() -> AsyncGenerator[AsyncSession, None]: # <-- AsyncGenerator로 변경, 마지막 None 제거
    async with AsyncSessionLocal() as session:
        yield session

# FastAPI 의존성 주입을 위한 타입 별칭
SessionDep = Annotated[AsyncSession, Depends(get_session)]