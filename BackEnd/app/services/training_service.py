import io
import os
import boto3
from botocore.exceptions import ClientError
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any

from app import storage
from app.models import Account, AFeature, SentenceFeature
from app.models.enums import RecordingTypeEnum
from app.models.voice_records import VoiceRecord, VoiceRecordCreate
from app.exceptions import PermissionDeniedError, BackEndInternalError, NotFoundError
from app.schemas.training import TrainingBasicUploadRequest, TrainingUploadUrlResponse, AdvancedTrainingResultResponse
from app.schemas.screening import AhScreeningResult as AFeaturesResponse, SentenceScreeningResult as SentenceFeaturesResponse
from app.services.praat_service import praat_service
from app.services.parkinson_model_service import parkinson_model_service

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
        s3_key = f"training-data/{req.patient_id}/{req.device_id}/{req.file_name}"
        
        record_create_data = VoiceRecordCreate(
            patient_id=req.patient_id,
            file_path=s3_key,
            type=req.type
        )
        new_record = VoiceRecord.model_validate(record_create_data)
        
        db.add(new_record)
        await db.commit()
        await db.refresh(new_record)
        
        presigned_url = s3_client.generate_presigned_url(
            ClientMethod='put_object',
            Params={'Bucket': S3_BUCKET_NAME, 'Key': s3_key},
            ExpiresIn=3600
        )
        
        return TrainingUploadUrlResponse(
            record_id=new_record.id, 
            upload_url=presigned_url
        )

    except Exception as e:
        await db.rollback()
        raise BackEndInternalError(f"DB 또는 S3 URL 생성 실패: {e}")

def _flatten_a_features_dict(nested_dict: Dict[str, Any]) -> Dict[str, Any]:
    """'a' 소리 분석 결과를 DB 저장을 위해 평탄화합니다."""
    flat_dict = {}
    jitter = nested_dict.get("jitter", {})
    shimmer = nested_dict.get("shimmer", {})
    
    flat_dict["jitter_local"] = jitter.get("local")
    flat_dict["jitter_rap"] = jitter.get("rap")
    flat_dict["jitter_ppq5"] = jitter.get("ppq5")
    flat_dict["jitter_ddp"] = jitter.get("ddp")
    
    flat_dict["shimmer_local"] = shimmer.get("local")
    flat_dict["shimmer_apq3"] = shimmer.get("apq3")
    flat_dict["shimmer_apq5"] = shimmer.get("apq5")
    flat_dict["shimmer_apq11"] = shimmer.get("apq11")
    flat_dict["shimmer_dda"] = shimmer.get("dda")
    
    flat_dict["hnr"] = nested_dict.get("hnr")
    flat_dict["nhr"] = nested_dict.get("nhr")
    flat_dict["f0"] = nested_dict.get("f0")
    flat_dict["max_f0"] = nested_dict.get("max_f0")
    flat_dict["min_f0"] = nested_dict.get("min_f0")
    
    return flat_dict

async def process_advanced_training(
    db: AsyncSession,
    s3_client: boto3.client,
    record_id: int,
    current_user: dict
) -> AdvancedTrainingResultResponse:
    """
    record_id에 해당하는 파일을 S3에서 가져와 AI 모델로 처리하고, 결과를 DB에 저장한 후 반환합니다.
    """
    statement = select(VoiceRecord).where(VoiceRecord.id == record_id)
    result = await db.execute(statement)
    record = result.scalars().first()

    if not record:
        raise NotFoundError("해당 음성 기록을 찾을 수 없습니다.")

    if record.patient_id != current_user.get("account_id"):
        raise PermissionDeniedError("접근 권한이 없습니다.")

    try:
        buffer = io.BytesIO()
        s3_client.download_fileobj(S3_BUCKET_NAME, record.file_path, buffer)
        buffer.seek(0)
        voice_data = buffer.read()

        response_result = None
        
        if record.type == RecordingTypeEnum.voice_a:
            ai_model_result = await praat_service.analyze_a_sound(voice_data)
            db_features_data = _flatten_a_features_dict(ai_model_result)
            new_features = AFeature(record_id=record.id, **db_features_data)
            response_result = AFeaturesResponse(**ai_model_result)

        elif record.type == RecordingTypeEnum.voice_sentence:
            ai_model_result = await parkinson_model_service.analyze_sentence(voice_data)
            new_features = SentenceFeature(record_id=record.id, **ai_model_result)
            response_result = SentenceFeaturesResponse(**ai_model_result)
        else:
            raise BackEndInternalError("알 수 없는 녹음 타입입니다.")

        db.add(new_features)
        await db.commit()
        
        return AdvancedTrainingResultResponse(
            record_id=record.id,
            result=response_result
        )

    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchKey':
            raise NotFoundError("S3에서 파일을 찾을 수 없습니다.")
        else:
            raise BackEndInternalError(f"S3 파일 다운로드 실패: {e}")
    except Exception as e:
        await db.rollback()
        raise BackEndInternalError(f"심화 훈련 처리 중 오류 발생: {e}")
