# db.py

from sqlmodel import create_engine, Session, SQLModel
from typing import Generator
import os
from typing_extensions import Annotated # Python 3.8/3.9에서 Annotated 사용 시 필요
from fastapi import Depends # Depends 임포트

# PostgreSQL 데이터베이스 URL 설정
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/fastapi_db")

# SQLModel 엔진 생성
engine = create_engine(DATABASE_URL, echo=True)

# 모든 SQLModel 테이블을 생성하는 함수
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    print("데이터베이스 테이블이 성공적으로 생성되었습니다.")

# FastAPI 의존성 주입을 위한 DB 세션 생성기
def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session

# FastAPI 의존성 주입을 위한 타입 별칭
SessionDep = Annotated[Session, Depends(get_session)]