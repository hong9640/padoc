# app/db.py

import os
import json
from typing import AsyncGenerator

# --- [수정] --- sqlalchemy.orm에서 async_sessionmaker를 임포트합니다.
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

# 설정 파일 경로
CONFIG_FILE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'db_access.json')

# 설정 파일 읽기
try:
    with open(CONFIG_FILE_PATH, 'r') as f:
        config = json.load(f)
except Exception as e:
    raise RuntimeError(f"App Error: Failed to load or parse db_access.json: {e}")

# 데이터베이스 설정 정보 추출
db_config = config.get("database", {})
DB_HOST = db_config.get("host")
DB_PORT = db_config.get("port")
DB_USERNAME = db_config.get("username")
DB_PASSWORD = db_config.get("password")
DB_NAME = db_config.get("db_name")
DB_SSL_CONFIG = db_config.get("ssl")

if not all([DB_HOST, DB_PORT, DB_USERNAME, DB_PASSWORD, DB_NAME]):
    raise ValueError("App Error: Missing database configuration in db_access.json.")

DATABASE_URL = f"mysql+asyncmy://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    connect_args={"ssl": DB_SSL_CONFIG} if DB_SSL_CONFIG is not None else {}
)


# --- [핵심 수정 부분] ---
# SessionMaker를 모듈 레벨에서 한 번만 생성합니다.
AsyncSessionMaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI 의존성 주입을 위한 비동기 데이터베이스 세션 생성기"""
    # 미리 만들어 둔 SessionMaker를 사용해 세션을 생성하고 반환합니다.
    async with AsyncSessionMaker() as session:
        yield session


async def create_db_and_tables():
    """SQLModel 메타데이터를 기반으로 모든 테이블을 비동기적으로 생성합니다."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    print("--- Database tables created successfully. ---")