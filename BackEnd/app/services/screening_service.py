# app/services/screening_service.py

from fastapi import UploadFile, HTTPException, status
from typing import Dict, Any, Union
import io
import asyncio
from app.models.enums import RecordingTypeEnum
from app.services import ai_service
from app.schemas.screening import AFeaturesResponse, SentenceFeaturesResponse
from app.exceptions import PermissionDeniedError, BackEndInternalError, BadRequestError


class ScreeningService:
    async def process_voice_for_screening(
        self,
        voice_file: UploadFile,
        voice_type: RecordingTypeEnum
    ) -> Union[AFeaturesResponse, SentenceFeaturesResponse]:
        """
        업로드된 파일을 바로 분석하고 결과를 반환합니다.
        """
        # 1. 업로드된 파일의 바이너리 데이터를 메모리에서 바로 읽어옵니다.
        #    - shutil.copyfileobj를 사용하는 대신, await file.read()를 사용합니다.
        voice_data = await voice_file.read()

        if not voice_data:
            raise BadRequestError(message="음성 파일이 비어있습니다.")

        try:
            # 2. AI 모델 서비스 호출
            # 여기서 ai 모델을 나중에 무조건 수정해야 합니다!!
            ai_model_result = await ai_service.process_voice_data(voice_data, voice_type)
            
            # 3. 모델 결과에 따라 응답 스키마로 변환
            if voice_type == RecordingTypeEnum.voice_a:
                return AFeaturesResponse(**ai_model_result)
            elif voice_type == RecordingTypeEnum.voice_sentence:
                return SentenceFeaturesResponse(**ai_model_result)
            else:
                raise BackEndInternalError(message=f"알 수 없는 음성 타입입니다: {voice_type}")

        except ValueError as e:
            raise BadRequestError(message=str(e))
        except Exception as e:
            raise BackEndInternalError(message=f"스크리닝 처리 중 오류 발생: {e}")

screening_service = ScreeningService()