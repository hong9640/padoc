from fastapi import APIRouter, Depends, File, UploadFile, Path

# TODO: 실제 사용자 인증 의존성(dependency)으로 교체해야 합니다.
# from ..dependencies import get_current_user

router = APIRouter(
    tags=["training", "dashboard"],
)

@router.post("/training/record", summary="훈련 음성 파일 제출")
async def submit_training_record(voice_file: UploadFile = File(...), current_user: dict = Depends(lambda: {})):
    """훈련 음성 파일을 받아서 분석을 하고 분석 결과를 보내줍니다."""
    # TODO: 훈련 기록 제출 및 분석 로직 구현
    return {"record_id": 1, "result_id": 1, "feedback_message": "좋습니다! 안정적으로 발성하셨어요."}

@router.get("/dashboard", summary="환자/보호자용 대시보드 전체 데이터 조회")
async def get_patient_dashboard(current_user: dict = Depends(lambda: {})):
    """환자/보호자가 확인하는 정보를 조회할 수 있도록 합니다."""
    # TODO: 환자/보호자용 대시보드 데이터 조회 로직 구현
    return {
        "today_training": {"target_phrase": "...", "target_count": 5},
        "training_history": [],
        "summary_message": "이번 주는 꾸준히 훈련했어요!",
        "updrs_graph_data": [{"date": "...", "score": 25}]
    }

@router.get("/dashboard/doctor/{patient_id}", summary="의사용 특정 환자 상세 데이터 조회")
async def get_patient_details_for_doctor(patient_id: int = Path(..., title="환자 ID"), current_user: dict = Depends(lambda: {})):
    """의사는 환자에 대한 상세 정보(ex: 음성 파일, 음성 특징 값)를 조회할 수 있습니다."""
    # TODO: 의사용 특정 환자 상세 데이터 조회 로직 구현
    return {"patient_info": {}, "metrics_history": [], "updrs_graph_data": []}

