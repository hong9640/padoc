import os
import io
import uuid
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from app.models.advanced_training_informations import AdvancedTrainingInformation
from app.schemas.training import AdvTrainingInfromation
from app import db, storage
from app.models import Account, AhFeatures, SentenceFeatures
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
    AhScreeningResult as AhFeaturesResponse,
    SentenceScreeningResult as SentenceFeaturessResponse,
)
from app.extern.praat_service import analyze_ah_sound
from app.extern.parkinson_model_service import analyze_sentence
import boto3
from botocore.exceptions import ClientError
from fastapi import Depends, HTTPException, status
import botocore
from app.schemas.base import SuccessResponse
import os
import uuid



S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
DEFAULT_EXPIRES_IN = 60 # 4분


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
    # TODO: 파일 상태 확인 스레드 프로토타입 추가

    # 스레드에 전달할 인자들
    args = {
        "s3_client": s3_client,
        "bucket_name": S3_BUCKET_NAME,
        "s3_key": s3_key,
    }

    # 스레드 생성
    polling_thread = threading.Thread(target=poll_s3_file_status, kwargs=args)

    # 스레드 시작 (백그라운드에서 폴링 시작)
    polling_thread.start()
    
    # 프로토타입 코드 끝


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



# 파일 확인 프로토타입 코드
"""
TODO: 파일 상태를 백엔드 내부의 별도의 스레드로 확인하는 프로토타입 코드입니다
추후 시스템 설계에서 메세지 큐 및 워커를 활용한 기능으로 대체될 예정입니다.
"""    


def check_s3_file_exists(s3_client, bucket_name: str, s3_key: str) -> bool:
    """
    주어진 S3 키(경로)에 파일이 존재하는지 확인합니다.

    Args:
        s3_client: Boto3 S3 클라이언트 객체입니다.
        bucket_name: 파일이 저장된 S3 버킷의 이름입니다.
        s3_key: 확인할 파일의 키(경로)입니다.

    Returns:
        파일이 존재하면 True, 그렇지 않으면 False를 반환합니다.
    """
    try:
        # head_object는 파일의 메타데이터를 요청합니다.
        # 파일이 존재하면 성공적으로 메타데이터를 반환합니다.
        s3_client.head_object(Bucket=bucket_name, Key=s3_key)
        return True
    except ClientError as e:
        # head_object는 파일이 없을 때 '404' 에러 코드를 포함한 ClientError를 발생시킵니다.
        if e.response['Error']['Code'] == '404':
            return False
        else:
            # 그 외 다른 에러(예: 접근 권한 없음)가 발생한 경우
            print(f"S3 확인 중 에러 발생: {e}")
            raise

# --- 사용법 ---
# s3 = boto3.client('s3')
# BUCKET = 'your-bucket-name'
# KEY = 'path/to/your/file.wav'

# if check_s3_file_exists(s3, BUCKET, KEY):
#     print(f"파일 '{KEY}'가 S3 버킷 '{BUCKET}'에 존재합니다.")
# else:
#     print(f"파일 '{KEY}'를 찾을 수 없습니다.")


import time
import threading
import app.extern.praat_service as praat_service


async def process_voice_features(
    db: AsyncSession,
    s3_client: botocore.client.BaseClient,
    record_id: int,
):
    """
    음성 파일의 특징을 추출하고 데이터베이스에 저장합니다.

    1. voice_record 테이블에서 record_id로 S3 키를 가져옵니다.
    2. S3에서 음성 데이터를 다운로드합니다.
    3. 음성 타입에 따라 Praat 서비스로 특징을 추출합니다.
    4. 추출된 특징을 해당 특징 테이블에 저장하고 voice_record에 연결합니다.
    """
    # 1. voice_record 정보 가져오기
    record = await db.get(VoiceRecord, record_id)
    if not record:
        raise NotFoundError(f"음성 기록(ID: {record_id})을 찾을 수 없습니다.")

    # 파일 상태를 처리 중으로 변경
    await update_voice_record_status(db, record_id, FileStatusEnum.PROCESSING)

    try:
        # 2. S3에서 데이터 다운로드
        s3_key = record.file_path
        response = s3_client.get_object(Bucket=S3_BUCKET_NAME, Key=s3_key)
        voice_data = response["Body"].read()

        # 3. 음성 타입에 따라 특징 추출
        if record.type == RecordingTypeEnum.voice_ah:
            # 'ah' 특징 추출 (nested schema)
            ah_features_nested = await praat_service.analyze_ah_sound(voice_data)
            
            # nested schema를 flat dictionary로 변환
            flat_features_dict = {
                "jitter_local": ah_features_nested.jitter.local,
                "jitter_rap": ah_features_nested.jitter.rap,
                "jitter_ppq5": ah_features_nested.jitter.ppq5,
                "jitter_ddp": ah_features_nested.jitter.ddp,
                "shimmer_local": ah_features_nested.shimmer.local,
                "shimmer_apq3": ah_features_nested.shimmer.apq3,
                "shimmer_apq5": ah_features_nested.shimmer.apq5,
                "shimmer_apq11": ah_features_nested.shimmer.apq11,
                "shimmer_dda": ah_features_nested.shimmer.dda,
                "hnr": ah_features_nested.hnr,
                "nhr": ah_features_nested.nhr,
                "f0": ah_features_nested.f0,
                "max_f0": ah_features_nested.max_f0,
                "min_f0": ah_features_nested.min_f0,
            }

            # 4. 특징 테이블에 저장
            new_ah_features = AhFeatures(
                record_id=record.id,
                **flat_features_dict
            )
            db.add(new_ah_features)

        elif record.type == RecordingTypeEnum.voice_sentence:
            # 문장 특징 추출
            sentence_features_data = await praat_service.analyze_sentence(voice_data)
            
            # 4. 특징 테이블에 저장
            new_sentence_features = SentenceFeatures(
                record_id=record.id,
                **sentence_features_data.model_dump()
            )
            db.add(new_sentence_features)
        
        else:
            # 지원하지 않는 타입이면 실패 처리
            raise ValueError(f"Unsupported recording type: {record.type}")

        # 변경사항 커밋
        await db.commit()

        # 파일 상태를 완료로 변경
        await update_voice_record_status(db, record_id, FileStatusEnum.COMPLETED)

    except Exception as e:
        # 에러 발생 시 롤백 및 상태 변경
        await db.rollback()
        await update_voice_record_status(db, record_id, FileStatusEnum.FAILED)
        # 에러 로깅 또는 재발생
        print(f"특징 추출 실패 (record_id: {record_id}): {e}")
        raise BackEndInternalError("특징 추출 과정에서 오류가 발생했습니다.")


async def poll_s3_file_status(
    s3_client,
    bucket_name: str,
    s3_key: str,
    interval_seconds: int = 5,
    timeout_seconds: int = DEFAULT_EXPIRES_IN,
    db: AsyncSession  = Depends(db.get_session),
):
    """
    지정된 시간 동안 주기적으로 S3 파일의 존재 여부를 확인합니다.

    Args:
        s3_client: Boto3 S3 클라이언트 객체입니다.
        bucket_name: S3 버킷 이름입니다.
        s3_key: 확인할 파일의 키(경로)입니다.
        interval_seconds: 확인 주기 (초) 입니다.
        timeout_seconds: 최대 확인 시간 (초) 입니다.
    """
    start_time = time.time()

    find_record_id_stm = select(VoiceRecord.id).where(VoiceRecord.file_path == s3_key)
    result = await db.execute(find_record_id_stm)
    record_file_id = result.scalars().first()

    while time.time() - start_time < timeout_seconds:
        # print(f"'{s3_key}' 파일 확인 중...")
        
        # 파일 존재 여부 확인 함수 호출
        if check_s3_file_exists(s3_client, bucket_name, s3_key):
            # print(f"🎉 파일 발견! '{s3_key}' 업로드 완료.")
            await update_voice_record_status(db, record_file_id, FileStatusEnum.UPLOAD_COMPLETED)
            process_voice_features(db, s3_client, record_file_id)
            return  # 파일을 찾았으면 함수 종료

        # 다음 확인까지 대기
        time.sleep(interval_seconds)
    
    # print(f"⌛️ 시간 초과. {timeout_seconds}초 내에 파일을 찾지 못했습니다.")
    await update_voice_record_status(db, record_file_id, FileStatusEnum.FAILED)
    return  # 파일을 찾았으면 함수 종료



# 프로토타입 코드는 여기까지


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

    if related_voice_record_id is not None:
        statement = select(VoiceRecord, VoiceRecord.id == related_voice_record_id)
        related_record = await db.execute(statement)
        related_record = related_record.scalars().first()

        if related_record is None:
            raise BackEndInternalError("접근하려는 연관 음성 데이터가 존재하지 않습니다.")

        related_record.related_voice_record_id = new_record.id

        db.add(related_record)
        await db.commit()
        await db.refresh(related_record)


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


async def process_advanced_training(
    db: AsyncSession,
    training_data: AdvTrainingInfromation,
    patient_id: int,
) -> SuccessResponse:
    
    try:
        # 1. DB에 저장할 새로운 레코드 객체를 생성합니다.
        new_training_record = AdvancedTrainingInformation(
            avg_score=training_data.avg_score,
            progress=training_data.progress,
            patient_id=patient_id,
        )

        # 생성된 객체를 DB 세션에 추가합니다.
        db.add(new_training_record)

        # 변경사항을 DB에 최종적으로 커밋(저장)합니다.
        await db.commit()

        # 성공 응답을 반환합니다.
        return SuccessResponse()

    except Exception as e:
        # DB 작업 중 에러가 발생하면 롤백하여 데이터 일관성을 유지합니다.
        await db.rollback()
        # 실제 운영 환경에서는 로깅(logging)을 통해 에러를 기록하는 것이 좋습니다.
        print(f"심화 훈련 결과 저장 실패: {e}")
        # 적절한 에러를 발생시켜 라우터에서 처리하도록 합니다.
        raise BackEndInternalError("데이터베이스 저장 중 오류가 발생했습니다.")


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



