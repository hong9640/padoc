from fastapi import UploadFile
from typing import Union
from app.models.enums import RecordingTypeEnum
from app.schemas.screening import AFeaturesResponse, SentenceFeaturesResponse
from app.exceptions import BackEndInternalError, BadRequestError
from app.services.praat_service import praat_service
from app.services.parkinson_model_service import parkinson_model_service


class ScreeningService:
    async def process_voice_for_screening(
        self,
        voice_file: UploadFile,
        voice_type: RecordingTypeEnum,
    ) -> Union[AFeaturesResponse, SentenceFeaturesResponse]:
        """
        업로드된 음성 파일을 AI 모델로 분석하고 결과를 반환합니다.
        이 함수는 데이터베이스에 결과를 저장하지 않습니다.
        """
        voice_data = await voice_file.read()
        if not voice_data:
            raise BadRequestError("음성 파일이 비어있습니다.")

        try:
            if voice_type == RecordingTypeEnum.voice_a:
                # 'a' 소리는 Praat 서비스로 분석
                analysis_result = await praat_service.analyze_a_sound(voice_data)
                return AFeaturesResponse(**analysis_result)
            
            elif voice_type == RecordingTypeEnum.voice_sentence:
                # 문장 소리는 Parkinson 모델 서비스로 분석
                analysis_result = await parkinson_model_service.analyze_sentence(voice_data)
                return SentenceFeaturesResponse(**analysis_result)
            
            else:
                # 이 경우는 발생하지 않아야 하지만, 안전장치로 추가
                raise BadRequestError(f"지원하지 않는 음성 타입입니다: {voice_type}")

        except ValueError as e:
            # 각 서비스에서 데이터가 없을 때 발생하는 오류 처리
            raise BadRequestError(str(e))
        except Exception as e:
            # 기타 예상치 못한 오류 처리
            raise BackEndInternalError(f"스크리닝 처리 중 오류 발생: {e}")


screening_service = ScreeningService()
