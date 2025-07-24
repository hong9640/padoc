from typing import Optional, List
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from pydantic import model_validator, ValidationError


class UserBase(SQLModel):
    username: str = Field(max_length=255, unique=True, index=True, nullable=False)
    full_name: str = Field(max_length=255, nullable=False)
    email: Optional[str] = Field(max_length=255, default=None, index=True)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str = Field(max_length=255, nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    doctors: List["Doctor"] = Relationship(back_populates="users", link_model="UserDoctorAccess")
    voice_information: List["VoiceInformation"] = Relationship(back_populates="patient")
    doctor_notes: List["DoctorNote"] = Relationship(back_populates="patient")
    calendar_events: List["CalendarEvent"] = Relationship(back_populates="patient")

class UserCreate(UserBase):
    password: str = Field(max_length=255, nullable=False)
    password_check: str = Field(max_length=255, nullable=False)

    @model_validator(mode='after')
    def check_passwords_match(self) -> 'UserCreate':
        if self.password != self.password_check:
            raise ValidationError.from_exception_data(
                title='UserCreate',
                errors=[
                    {
                        'loc': ('password', 'password_check'),
                        'msg': '비밀번호가 일치하지 않습니다.',
                        'type': 'value_error.password_mismatch',
                    }
                ]
            )
        return self

class UserRead(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class UserUpdate(SQLModel):
    full_name: Optional[str] = Field(max_length=255, default=None)
    email: Optional[str] = Field(max_length=255, default=None)
    phone_number: Optional[str] = Field(max_length=20, default=None)
    address: Optional[str] = Field(max_length=500, default=None)

class UserPasswordUpdate(SQLModel):
    current_password: str = Field(nullable=False)
    new_password: str = Field(max_length=255, nullable=False)
    new_password_check: str = Field(max_length=255, nullable=False)

    @model_validator(mode='after')
    def check_new_passwords_match(self) -> 'UserPasswordUpdate':
        if self.new_password != self.new_password_check:
            raise ValidationError.from_exception_data(
                title='UserPasswordUpdate',
                errors=[
                    {
                        'loc': ('new_password', 'new_password_check'),
                        'msg': '새 비밀번호가 일치하지 않습니다.',
                        'type': 'value_error.new_password_mismatch',
                    }
                ]
            )
        return self