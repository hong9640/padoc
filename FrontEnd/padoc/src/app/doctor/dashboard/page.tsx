// app/doctor/dashboard/page.tsx
// 이 컴포넌트는 의사 대시보드 페이지를 렌더링합니다.
'use client';

import React, { useEffect, useMemo, useCallback, useState } from 'react';
import { useRouter } from 'next/navigation';
import useUserStore from '@/store/userStore';
import useAuthStore from '@/store/authStore';
import { authenticatedGet } from '@/utils/api';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import SubmitButton from '@/components/atoms/submitButton';
import PatientVoiceTrainingTable from '@/components/molecules/patientVoiceTrainingTable';
import DoctorSidebar from '@/components/molecules/doctorSidebar';
import RadarChart from '@/components/atoms/radarChart';
import usePatientTrainingStore from '@/store/patientTrainingInformationStore';

import useSelectedPatientStore from '@/store/selectedPatientStore';

const doctorTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '최대발성지속시간(MPT)', path: '/doctor/datatable/ah' },
  { label: '문장 발성', path: '/doctor/datatable/sentence' },
  { label: '개인정보', path: '/doctor/profile' },
];

export default function DoctorDashboardPage() {
  const router = useRouter();
  const { userData, setUser } = useUserStore();
  const { voiceData, loading, error, reset, fetchedNoDataForPatient, fetchVoiceData } = usePatientTrainingStore();
  const { selectedPatient, setSelectedPatient, clearSelectedPatient } = useSelectedPatientStore();
  const { accessToken, role, isAuthenticated, isInitialized } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);

  // 인증 상태 확인 - 초기화 완료 후에만 실행
  useEffect(() => {
    if (!isInitialized) {
      return; // 아직 초기화되지 않았으면 대기
    }

    // 인증되지 않았거나 의사가 아닌 경우 홈으로 리다이렉션
    if (!isAuthenticated) {
      router.push('/');
      return;
    }
    
    if (role !== 'doctor') {
      router.push('/');
      return;
    }

    setIsLoading(false);
  }, [isAuthenticated, role, router, isInitialized]);

  useEffect(() => {
    if (selectedPatient && isAuthenticated && accessToken) {
      fetchVoiceData(selectedPatient.account_id, accessToken);
    }
  }, [selectedPatient, isAuthenticated, accessToken, fetchVoiceData]);

  const handleSelectPatient = useCallback((id: number | null, name: string) => {
    if (id !== null) {
      setSelectedPatient({ account_id: id, full_name: name });
    } else {
      clearSelectedPatient();
      reset();
    }
  }, [setSelectedPatient, clearSelectedPatient, reset]);

  useEffect(() => {
    const fetchProfile = async () => {
      if (!isAuthenticated || !isInitialized) {
        return;
      }
      if (!userData) {
        try {
          const { data, error } = await authenticatedGet('/users/profile');
          if (error) {
            return;
          }
          setUser(data);
        } catch (error) {
          // 에러 처리
        }
      }
    };
    fetchProfile();
  }, [isAuthenticated, isInitialized, userData, setUser]);

  const handleRequestConnection = async () => {
    await router.push('/doctor/connection');
  };

  const latestAhData = useMemo(() => {
    const ahData = voiceData
      .filter(d => d.recording_type === 'voice_ah')
      .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());

    return {
      latestAh: ahData.length > 0 ? ahData[0] : null,
      secondLatestAh: ahData.length > 1 ? ahData[1] : null,
    };
  }, [voiceData]);

  // 초기화 중이거나 로딩 중이면 로딩 표시
  if (!isInitialized || isLoading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <p>로딩 중...</p>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', padding: '1rem' }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>{userData?.full_name ?? '의사'}님, 안녕하세요!</h1>
        <LogoutButton />
      </header>

      <NavBar tabs={doctorTabs} />

      <SubmitButton
        value='환자 연결 신청'
        onClick={handleRequestConnection}
        height='40px'
        width='100%'
        backgroundColor='#113172'
        color='white'
        fontSize='1rem'
        borderRadius='8px'
        border='none'
      />

      <div style={{ display: 'flex', gap: '2rem', alignItems: 'flex-start' }}>
        <DoctorSidebar onSelectPatient={handleSelectPatient} />

        <section style={{ flex: 1 }}>
          {selectedPatient ? (
            <>
              <h2 style={{ color: '#113172' }}>{selectedPatient.full_name}님의 훈련 데이터</h2>
              {loading && <p>로딩 중…</p>}
              {error && <p style={{ color: 'red' }}>{error}</p>}
              {!loading && !error && (
                fetchedNoDataForPatient[selectedPatient.account_id] ? (
                  <p>훈련 정보가 없습니다.</p>
                ) : voiceData.length > 0 ? (
                  <div>
                    <PatientVoiceTrainingTable data={voiceData} />
                    {latestAhData.latestAh ? (
                      <div>
                        <div className="mt-6 p-4 bg-blue-50 rounded-lg">
                          <h4 className="text-lg font-semibold mb-2 text-blue-800">비교 설명</h4>
                          <div className="text-sm text-blue-700">
                            <p>• <strong>파란색</strong>: {latestAhData.latestAh.created_at}</p>
                            {latestAhData.secondLatestAh ? (
                              <div>
                                <p>• <strong>빨간색</strong>: {latestAhData.secondLatestAh.created_at}</p>
                                <p>• 차트에서 두 데이터의 차이점을 시각적으로 비교할 수 있습니다.</p>
                              </div>
                            ) : (
                              <div>
                                <p>• <strong>연두색 영역</strong>: 정상 범위</p>
                                <p>• 정상 범위와 비교하여 현재 상태를 확인할 수 있습니다.</p>
                              </div>
                            )}
                            <p>• 자세한 날짜 비교는 발성 페이지에서 가능합니다.</p>
                          </div>
                        </div>
                        <RadarChart
                          data1={latestAhData.latestAh}
                          data2={latestAhData.secondLatestAh || undefined}
                        />
                      </div>
                    ) : (
                      <div className="text-center py-8 text-gray-500">
                        최근의 /아/ 발성 데이터가 없습니다.
                      </div>
                    )}
                  </div>
                ) : (
                  <p>훈련 정보가 없습니다.</p>
                )
              )}
            </>
          ) : (
            <p>환자를 선택해주세요.</p>
          )}
        </section>
      </div>
    </div>
  );
}