import pytest
from httpx import AsyncClient
from datetime import date, timedelta

@pytest.mark.asyncio
async def test_get_patient_dashboard_success(client: AsyncClient, mocker):
    """환자 대시보드 조회 성공 테스트"""
    # Mocking the service function
    mock_get_patient_training_history = mocker.patch(
        "app.services.dashboard_service.get_patient_training_history",
        return_value=[]
    )
    
    response = await client.get("/dashboard/patient")
    
    assert response.status_code == 200
    response_json = response.json()
    assert "trainings" in response_json
    mock_get_patient_training_history.assert_called_once()

@pytest.mark.asyncio
async def test_get_patient_dashboard_invalid_date_range(client: AsyncClient):
    """잘못된 날짜 범위로 환자 대시보드 조회 실패 테스트"""
    start_date = date.today()
    end_date = start_date - timedelta(days=1)
    
    response = await client.get(f"/dashboard/patient?start_date={start_date}&end_date={end_date}")
    
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_get_patient_details_for_doctor_success(client: AsyncClient, mocker):
    """의사의 환자 상세 대시보드 조회 성공 테스트"""
    # Mocking the service and connection functions
    mock_check_connection = mocker.patch(
        "app.services.users_service.connection_service.check_connection",
        return_value=True
    )
    mock_get_patient_voice_records = mocker.patch(
        "app.services.dashboard_service.get_patient_voice_records",
        return_value=[]
    )
    
    patient_id = 1
    response = await client.get(f"/dashboard/doctor/{patient_id}")
    
    assert response.status_code == 200
    response_json = response.json()
    assert "voices" in response_json
    mock_check_connection.assert_called_once()
    mock_get_patient_voice_records.assert_called_once()

@pytest.mark.asyncio
async def test_get_patient_details_for_doctor_no_permission(client: AsyncClient, mocker):
    """권한 없는 의사의 환자 상세 대시보드 조회 실패 테스트"""
    # Mocking the connection function to return False
    mocker.patch(
        "app.services.users_service.connection_service.check_connection",
        return_value=False
    )
    
    patient_id = 1
    response = await client.get(f"/dashboard/doctor/{patient_id}")
    
    assert response.status_code == 403
