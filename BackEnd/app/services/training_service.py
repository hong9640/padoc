# app/services/training_service.py
import io
import os
import boto3
from botocore.exceptions import ClientError
from fastapi import HTTPException
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from app import storage
from app.models import Account, AFeature, SentenceFeature
from app.models.enums import RecordingTypeEnum
from app.models.voice_records import VoiceRecord, VoiceRecordCreate
from app.exceptions import PermissionDeniedError, BackEndInternalError
from app.schemas.training import TrainingBasicUploadRequest, TrainingUploadUrlResponse, AdvancedTrainingRequest, AdvancedTrainingResultResponse, AFeaturesSchema, SentenceFeaturesSchema

S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

async def generate_presigned_url_and_create_record(
    db: AsyncSession,
    s3_client: boto3.client,
    req: TrainingBasicUploadRequest
) -> TrainingUploadUrlResponse:
    """
    훈련 음성 파일 업로드를 위해 DB 레코드를 생성하고 S3 업로드 URL을 반환합니다.
    """
    try:
        # DB 모델에 device_id가 없으므로, 파일 경로에만 사용
        s3_key = f"training-data/{req.patient_id}/{req.device_id}/{req.file_name}"
        
        # 1. DB에 VoiceRecord 레코드 생성
        # VoiceRecordCreate 스키마를 사용하여 유효성 검사 및 객체 생성
        record_create_data = VoiceRecordCreate(
            patient_id=req.patient_id,
            file_path=s3_key,
            type=req.type
        )
        new_record = VoiceRecord.model_validate(record_create_data)
        
        db.add(new_record)
        await db.commit()
        await db.refresh(new_record)
        
        # 2. S3 Pre-signed URL 생성
        presigned_url = s3_client.generate_presigned_url(
            ClientMethod='put_object',
            Params={'Bucket': S3_BUCKET_NAME, 'Key': s3_key},
            ExpiresIn=3600  # 1시간 유효
        )
        
        return TrainingUploadUrlResponse(
            record_id=new_record.id, 
            upload_url=presigned_url
        )

    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"DB 또는 S3 URL 생성 실패: {e}")

async def process_advanced_training(
    db: AsyncSession,
    s3_client: boto3.client,
    record_id: int,
    current_user: Account
) -> AdvancedTrainingResultResponse:
    """
    record_id에 해당하는 파일을 S3에서 가져와 AI 모델로 처리합니다.
    """
    statement = select(VoiceRecord).where(VoiceRecord.id == record_id)
    result = await db.execute(statement)
    record = result.scalars().first()

    if not record:
        raise HTTPException(status_code=404, detail="해당 음성 기록을 찾을 수 없습니다.")

    if record.patient_id != current_user.id:
        raise PermissionDeniedError("접근 권한이 없습니다.")

    try:
        buffer = io.BytesIO()
        s3_client.download_fileobj(S3_BUCKET_NAME, record.file_path, buffer)
        buffer.seek(0)
        voice_data = buffer.read()

        # --- AI 모델 처리 로직을 별도의 서비스로 분리 ---
        ai_model_result = await process_voice_data(voice_data, record.type)
        # --- 분기 로직은 ai_service.py 안에서 처리됨 ---
        
        # AI 모델 결과 DB에 저장
        if record.type == RecordingTypeEnum.voice_a:
            new_features = AFeature(record_id=record.id, **ai_model_result)
            response_result = AFeaturesSchema(record_id=record.id, **ai_model_result)
        elif record.type == RecordingTypeEnum.voice_sentence:
            new_features = SentenceFeature(record_id=record.id, **ai_model_result)
            response_result = SentenceFeaturesSchema(record_id=record.id, **ai_model_result)
        else:
            raise BackEndInternalError("AI 모델 처리 결과가 유효하지 않습니다.")

        db.add(new_features)
        await db.commit()
        await db.refresh(new_features)
        
        # 최종 결과 반환
        return AdvancedTrainingResultResponse(
            record_id=record.id,
            result=response_result
        )

    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchKey':
            raise HTTPException(status_code=404, detail="S3에서 파일을 찾을 수 없습니다.")
        else:
            raise BackEndInternalError(f"S3 파일 다운로드 실패: {e}")
    except Exception as e:
        raise BackEndInternalError(f"심화 훈련 처리 중 오류 발생: {e}")
    
async def process_voice_data(voice_data: bytes, voice_type: RecordingTypeEnum) -> Dict[str, Any]:
    """
    음성 데이터를 AI 모델로 처리하고 결과를 반환합니다.
    """
    # --- AI 모델 처리를 위한 임시 플레이스홀더 데이터 반환 ---
    # 실제 로직에서는 voice_data를 AI 모델에 전달하고, 
    # voice_type에 따라 적절한 모델을 호출하는 코드가 들어갑니다.

    if voice_type == RecordingTypeEnum.voice_a:
        # 만약 음성 타입이 a음성이면 아래의 ai 모델을 수행하고 결과를 return합니다.
        ai_result = await call_ai_model_for_voice_a(voice_data)
        return ai_result
        # return {
        #     "jitter_local": 0.5,
        #     "jitter_rap": 0.2,
        #     "jitter_ppq5": 0.1,
        #     "jitter_ddp": 0.1,
        #     "shimmer_local": 0.1,
        #     "shimmer_apq3": 0.1,
        #     "shimmer_apq5": 0.1,
        #     "shimmer_apq11": 0.1,
        #     "shimmer_dda": 0.1,
        #     "hnr": 0.1,
        #     "nhr": 0.1,
        #     "f0": 120.0,
        #     "max_f0": 130.0,
        #     "min_f0": 110.0,
        # }
    
    elif voice_type == RecordingTypeEnum.voice_sentence:
        # 만약 음성 타입이 문장이라면 아래의 ai 모델을 돌려 결과를 출력합니다.
        ai_result = await call_ai_model_for_voice_sentence(voice_data)
        return ai_result
        # return {
        #     "cpp": 0.5,
        #     "csid": 0.2,
        #     "sampling_data": {"sample1": 1.1, "sample2": 2.2},
        # }

    else:
        # 알 수 없는 음성 타입은 처리할 수 없으므로 예외를 발생
        raise ValueError(f"알 수 없는 음성 타입: {voice_type}")