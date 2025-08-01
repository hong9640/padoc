# app/routers/users/profile.py
from datetime import datetime
from typing import Union

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas.base import ErrorResponse
from app.schemas.profile import (DoctorWithAccountId, PatientWithAccountId,
                                 UpdateProfileRequest)
from app.services import auth_service
from app.services.users_service import profile_service

router = APIRouter(
    prefix="/connections",
    tags=["connections"],
)