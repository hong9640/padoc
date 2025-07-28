# app/db.py

import os
import json 
from typing import Generator
from sqlmodel import create_engine, Session, SQLModel

CONFIG_FILE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'db_access.json')

# 설정 파일을 읽어와 파싱합니다.
try:
    with open(CONFIG_FILE_PATH, 'r') as f:
        config = json.load(f)
except FileNotFoundError:
    raise RuntimeError(f"Config file not found at {CONFIG_FILE_PATH}. Please create config.json.")
except json.JSONDecodeError:
    raise RuntimeError(f"Error decoding JSON from {CONFIG_FILE_PATH}. Check JSON format.")

# 데이터베이스 설정 정보 추출
db_config = config.get("database", {})
DB_HOST = db_config.get("host") 
DB_PORT = db_config.get("port")
DB_USERNAME = db_config.get("username")
DB_PASSWORD = db_config.get("password")
DB_NAME = db_config.get("db_name")
DB_CONNECT_ARGS = db_config.get("connect_args", {}) 

# 필수 DB 설정 값이 누락되었는지 확인
if not all([DB_HOST, DB_PORT, DB_USERNAME, DB_PASSWORD, DB_NAME]):
    raise ValueError(
        "Missing database configuration in config.json. "
        "Please check 'host', 'port', 'username', 'password', 'db_name'."
    )

DATABASE_URL = (
    f"mysql+mysqlconnector://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL, echo=True, connect_args=DB_CONNECT_ARGS)

def create_db_and_tables():
    """
    SQLModel.metadata에 등록된 모든 SQLModel 클래스들을 기반으로 
    데이터베이스 테이블을 생성합니다.
    """
    print("Creating database tables...")
    SQLModel.metadata.create_all(engine)
    print("Database tables created (or already exist).")

def get_session() -> Generator[Session, None, None]:
    """
    FastAPI 엔드포인트에서 DB 세션을 얻기 위한 의존성 주입 함수.
    `yield`를 사용하여 세션이 요청 처리 후에 자동으로 닫히도록 합니다.
    """
    with Session(engine) as session:
        yield session