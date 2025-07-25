# app/models/auth.py

from sqlmodel import SQLModel

class Token(SQLModel):
    """
    JWT 토큰 응답의 형태를 정의하는 Pydantic 모델.
    access_token과 token_type 필드를 포함합니다.
    """
    access_token: str
    token_type: str = "bearer" # 토큰 타입, 기본값은 "bearer"