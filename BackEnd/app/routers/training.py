from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import boto3
from app import storage
from app import db
from app.schemas.training import (
    TrainingBasicUploadRequest, 
    TrainingUploadUrlResponse, 
    AdvancedTrainingRequest, 
    AdvancedTrainingResultResponse, 
    UploadStatusResponse, 
    UploadStatusRequest
)
from app.services import training_service
from app.models import Account
from app.services import auth_service
from app.schemas.base import ErrorResponse
from app.exceptions import PermissionDeniedError


router = APIRouter(
    prefix="/training",
    tags=["training"],
)

@router.post(
        "/upload", 
        response_model=TrainingUploadUrlResponse,
        responses={
        409: {"model": ErrorResponse, "description": "ID가 중복될 경우"},
        500: {"model": ErrorResponse, "description": "서버 내부 오류로 인한 실패"},
        },
    )
async def submit_training_file(
    payload: TrainingBasicUploadRequest,
    current_user: dict = Depends(auth_service.get_current_active_session_info),
    s3_client: boto3.client = Depends(storage.get_s3_client),
    session: AsyncSession = Depends(db.get_session),
):
    """
    훈련 음성 파일 제출을 위한 업로드 URL을 반환합니다.
    """
    account_id = current_user.get("account_id")
    if account_id != payload.patient_id:
        raise PermissionDeniedError("환자가 아닙니다.")

    return await training_service.generate_presigned_url_and_create_record(
        db=session,
        s3_client=s3_client,
        req=payload
    )

@router.post(
        "/basic", 
        response_model=TrainingUploadUrlResponse,
        responses={
        409: {"model": ErrorResponse, "description": "ID가 중복될 경우"},
        500: {"model": ErrorResponse, "description": "서버 내부 오류로 인한 실패"},
        },
    )
async def submit_training_file(
    payload: TrainingBasicUploadRequest,
    current_user: dict = Depends(auth_service.get_current_active_session_info),
    s3_client: boto3.client = Depends(storage.get_s3_client),
    session: AsyncSession = Depends(db.get_session),
):
    """
    훈련 음성 파일 제출을 위한 업로드 URL을 반환합니다.
    """
    account_id = current_user.get("account_id")
    if account_id != payload.patient_id:
        raise PermissionDeniedError("환자가 아닙니다.")

    return await training_service.generate_presigned_url_and_create_record(
        db=session,
        s3_client=s3_client,
        req=payload
    )

@router.post(
        "/advanced", 
        response_model=AdvancedTrainingResultResponse,
        responses={
        409: {"model": ErrorResponse, "description": "ID가 중복될 경우"},
        500: {"model": ErrorResponse, "description": "서버 내부 오류로 인한 실패"},
            },
        )
async def submit_advanced_training_result(
    payload: AdvancedTrainingRequest,
    current_user: dict = Depends(auth_service.get_current_active_session_info),
    s3_client: boto3.client = Depends(storage.get_s3_client),
    session: AsyncSession = Depends(db.get_session)
):
    """
    심화 훈련을 시작하고, AI 모델 처리 결과를 반환합니다.
    """
    return await training_service.process_advanced_training(
        db=session,
        s3_client=s3_client,
        record_id=payload.record_id,
        current_user=current_user
    )

@router.get(
        "/basic/upload_status/{record_id}", 
        response_model=UploadStatusResponse,
        responses={
        500: {"model": ErrorResponse, "description": "서버 내부 오류로 인한 실패"},
        },
        )
async def get_upload_status(
    record_id: int,
    current_user: dict = Depends(auth_service.get_current_active_session_info),
    session: AsyncSession = Depends(db.get_session)
):
    
    return await training_service.process_check_status(
        db=session,
        record_id=record_id,
        current_user=current_user
    )