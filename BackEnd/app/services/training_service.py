import os
import io
import uuid
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from app import storage
from app.models import Account, AFeature, SentenceFeature
from app.models.enums import FileStatusEnum, RecordingTypeEnum
from app.models.voice_records import VoiceRecord, VoiceRecordCreate
from app.exceptions import PermissionDeniedError, BackEndInternalError, NotFoundError
from app.schemas.training import (
    BasicTrainingUploadRequest,
    TrainingBasicUploadResponse,
    AdvancedTrainingResultResponse,
    UploadStatusResponse
)
from app.schemas.screening import (
    AhScreeningResult as AFeaturesResponse,
    SentenceScreeningResult as SentenceFeaturesResponse,
)
from app.extern.praat_service import analyze_ah_sound
from app.extern.parkinson_model_service import analyze_sentence
import boto3
from botocore.exceptions import ClientError
from fastapi import HTTPException, status
import botocore



S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
DEFAULT_EXPIRES_IN = 3600


def generate_s3_key(base_dir: str, patient_id: int, original_filename: str) -> str:
    """
    S3 객체 키(경로)를 안전하고 고유한 방식으로 생성합니다.

    Args:
        base_dir: S3 버킷 내의 최상위 디렉터리 (예: "training-data").
        patient_id: 사용자 ID.
        original_filename: 사용자가 업로드한 원본 파일 이름 (확장자 추출용).

    Returns:
        생성된 S3 객체 키 (예: "training-data/123/a1b2c3d4-....wav").
    """
    # 1. 원본 파일명에서 확장자만 안전하게 추출합니다.
    _, extension = os.path.splitext(original_filename)

    # 2. UUID를 사용해 고유하고 안전한 새 파일명을 생성합니다.
    unique_filename = f"{uuid.uuid4()}{extension}"

    # 3. f-string이나 os.path.join 대신 '/'로 명시적으로 결합합니다.
    #    S3 경로는 항상 '/'를 사용하기 때문입니다.
    return "/".join([base_dir, str(patient_id), unique_filename])


async def create_upload_presigned_url(
    s3_client: boto3.client, s3_key: str, expires_in: int = DEFAULT_EXPIRES_IN
) -> str:
    presigned_url = s3_client.generate_presigned_url(
        ClientMethod="put_object",
        Params={"Bucket": S3_BUCKET_NAME, "Key": s3_key},
        ExpiresIn=expires_in,
    )
    return presigned_url


async def create_download_presigned_url(
    s3_client: boto3.client, s3_key: str, expires_in: int = DEFAULT_EXPIRES_IN
) -> str:
    """
    S3 객체 다운로드를 위한 Presigned URL을 생성합니다.

    Args:
        s3_client: Boto3 S3 클라이언트 객체입니다.
        s3_key: 다운로드할 파일의 S3 키(경로)입니다.
        expires_in: URL의 만료 시간(초)입니다.

    Returns:
        생성된 Presigned URL 문자열을 반환합니다. 실패 시 None을 반환할 수 있습니다.
    """
    presigned_url = s3_client.generate_presigned_url(
        ClientMethod="get_object",  # 👈 'put_object'를 'get_object'로 변경
        Params={"Bucket": S3_BUCKET_NAME, "Key": s3_key},
        ExpiresIn=expires_in,
    )
    return presigned_url


async def create_voice_record(
    db: AsyncSession,
    file_path: str,
    patient_id: int,
    type: RecordingTypeEnum,
    related_voice_record_id: int = None,
) -> int:
    """
    훈련 음성 파일 업로드를 위해 DB 레코드를 생성
    """

    record_create_data = VoiceRecordCreate(
        patient_id=patient_id,
        file_path=file_path,
        type=type,
        related_voice_record_id=related_voice_record_id,
    )
    new_record = VoiceRecord.model_validate(record_create_data)

    db.add(new_record)
    await db.commit()
    await db.refresh(new_record)

    return new_record.id

async def update_voice_record_status(
    db: AsyncSession, record_id: int, new_status: FileStatusEnum
) -> None:
    """
    주어진 record_id에 해당하는 음성 기록의 상태(status)를 업데이트합니다.

    Args:
        db: 데이터베이스 세션입니다.
        record_id: 상태를 변경할 음성 기록의 고유 ID입니다.
        new_status: 변경할 새로운 상태 값 (FileStatusEnum) 입니다.

    Raises:
        NotFoundError: 주어진 record_id에 해당하는 음성 기록이 없을 경우 발생합니다.
    """
    # 1. ID를 기반으로 업데이트할 음성 기록을 조회합니다.
    record_to_update = await db.get(VoiceRecord, record_id)

    # 2. 해당 기록이 없으면 에러를 발생시킵니다.
    if not record_to_update:
        raise NotFoundError(f"음성 기록(ID: {record_id})을 찾을 수 없습니다.")

    # 3. 객체의 상태를 새로운 상태로 변경합니다.
    record_to_update.status = new_status

    # 4. 변경사항을 DB에 커밋(저장)합니다.
    #    (db.add는 객체가 세션에 이미 있으므로 생략 가능하지만, 명시적으로 추가해도 괜찮습니다.)
    db.add(record_to_update)
    await db.commit()
    await db.refresh(record_to_update)


    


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
    db: AsyncSession, s3_client: boto3.client, record_id: int, current_user: dict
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

        if record.type == RecordingTypeEnum.voice_ah:
            ai_model_result = await analyze_ah_sound(voice_data)
            db_features_data = _flatten_a_features_dict(ai_model_result)
            new_features = AFeature(record_id=record.id, **db_features_data)
            response_result = AFeaturesResponse(**ai_model_result)

        elif record.type == RecordingTypeEnum.voice_sentence:
            ai_model_result = await analyze_sentence(voice_data)
            new_features = SentenceFeature(record_id=record.id, **ai_model_result)
            response_result = SentenceFeaturesResponse(**ai_model_result)
        else:
            raise BackEndInternalError("알 수 없는 녹음 타입입니다.")

        db.add(new_features)
        await db.commit()

        return AdvancedTrainingResultResponse(
            record_id=record.id, result=response_result
        )

    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            raise NotFoundError("S3에서 파일을 찾을 수 없습니다.")
        else:
            raise BackEndInternalError(f"S3 파일 다운로드 실패: {e}")
    except Exception as e:
        await db.rollback()
        raise BackEndInternalError(f"심화 훈련 처리 중 오류 발생: {e}")

async def process_check_status(
    db: AsyncSession, record_id: int, current_user: dict
) -> UploadStatusResponse:
    """
    db에서 record_id에 해당하는 status를 확인해 iot에 상태를 보냅니다.
    """
    statement = select(VoiceRecord).where(VoiceRecord.id == record_id)
    result = await db.execute(statement)
    record = result.scalars().first()
    
    if record.patient_id != int(current_user.get("account_id")):
        raise PermissionDeniedError("접근 권한이 없습니다.")
    
    if not record:
        raise NotFoundError("해당 음성 기록을 찾을 수 없습니다.")
    
    return UploadStatusResponse(status=record.status)

async def generate_download_url_for_patient(
    db: AsyncSession,
    s3_client: botocore.client.BaseClient,
    record_id: int,
    patient_id: int,
) -> str:
    """
    환자 본인의 음성 파일 다운로드 URL을 생성합니다.
    """
    # 1. record_id로 VoiceRecord 조회
    statement = select(VoiceRecord).where(VoiceRecord.id == record_id)
    result = await db.execute(statement)
    record = result.scalars().first()

    # 2. 레코드 존재 여부 및 소유권 확인
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID가 {record_id}인 레코드를 찾을 수 없습니다."
        )

    if record.patient_id != int(patient_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="자신의 데이터에만 접근할 수 있습니다."
        )
    
    # 3. S3 키 생성
    s3_key = record.file_path
    

    # 4. Presigned URL 생성
    download_url = await create_download_presigned_url(
        s3_client,
        s3_key,
    )

    return download_url

