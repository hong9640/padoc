import tempfile
import os
from fastapi import UploadFile, HTTPException
from typing import Union
from fastapi.concurrency import run_in_threadpool

from app.models.enums import RecordingTypeEnum
from app.schemas.screening import AhScreeningResult, SentenceScreeningResult
from app.exceptions import BackEndInternalError, BadRequestError
from app.extern import praat_ah_real as praat, parkins_model_service_real as ai


async def process_voice_for_screening(
    voice_file: UploadFile,
    voice_type: RecordingTypeEnum,
) -> Union[AhScreeningResult, SentenceScreeningResult]:
    """
    업로드된 음성 파일을 AI 모델로 분석하고 결과를 반환합니다.
    이 함수는 인증이 필요 없으며, 데이터베이스에 결과를 저장하지 않습니다.

    Args:
        voice_file: 사용자가 업로드한 음성 파일 (multipart/form-data).
        voice_type: 음성 녹음의 종류. 'voice_ah' 또는 'voice_sentence' 중 하나입니다.

    Returns:
        voice_type에 따라 'a' 발음 분석 결과(AFeaturesResponse) 또는
        문장 발음 분석 결과(SentenceFeaturesResponse)를 반환합니다.

    Raises:
        BadRequestError: 음성 파일이 비어 있거나 처리할 수 없는 경우 발생합니다.
        BackEndInternalError: 음성 분석 중 서버 내부 오류가 발생한 경우 발생합니다.
    """
    if not voice_file.filename.lower().endswith(".wav"):
        raise BadRequestError("파일 확장자는 .wav여야 합니다.")

    voice_data = await voice_file.read()
    if not voice_data:
        raise BadRequestError("음성 파일이 비어있습니다.")

    if voice_type == RecordingTypeEnum.voice_ah:
        # 'a' 소리는 Praat 서비스로 분석
        # 문장 소리는 동기 함수이므로, 임시 파일에 저장하고 스레드 풀에서 실행
        temp_file_handle, temp_file_path = tempfile.mkstemp(suffix=".wav")
        try:
            # voice_data를 임시 파일에 쓴다
            with os.fdopen(temp_file_handle, 'wb') as temp_file:
                temp_file.write(voice_data)

            # 동기 함수를 스레드 풀에서 실행하여 블로킹 방지
            # ai.predict_parkinsons_from_single_file 함수는 파일 경로를 인자로 받음
            probability = await run_in_threadpool(praat.extract_features, temp_file_path)
            
            if probability is None:
                raise BackEndInternalError("음성 파일 분석에 실패했습니다.")

            return AhScreeningResult.model_validate(probability)
        finally:
            # 임시 파일 삭제
            os.remove(temp_file_path)

    elif voice_type == RecordingTypeEnum.voice_sentence:
        # 문장 소리는 동기 함수이므로, 임시 파일에 저장하고 스레드 풀에서 실행
        temp_file_handle, temp_file_path = tempfile.mkstemp(suffix=".wav")
        try:
            # voice_data를 임시 파일에 쓴다
            with os.fdopen(temp_file_handle, 'wb') as temp_file:
                temp_file.write(voice_data)

            # 동기 함수를 스레드 풀에서 실행하여 블로킹 방지
            # ai.predict_parkinsons_from_single_file 함수는 파일 경로를 인자로 받음
            probability = await run_in_threadpool(ai.predict_parkinsons_from_single_file, temp_file_path)
            
            if probability is None:
                raise BackEndInternalError("음성 파일 분석에 실패했습니다.")

            # 스키마에 맞게 결과 데이터 구성
            analysis_result = {"ai_score": probability}
            return SentenceScreeningResult.model_validate(analysis_result)

        finally:
            # 임시 파일 삭제
            os.remove(temp_file_path)

    else:
        # 이 경우는 발생하지 않아야 하지만, 안전장치로 추가
        raise BadRequestError(f"지원하지 않는 음성 타입입니다: {voice_type}")