// app/doctor/dashboard/page.tsx
// 이 컴포넌트는 의사 대시보드 페이지를 렌더링합니다.
'use client';

import React, { useEffect, useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import useUserStore from '@/store/userStore';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import SubmitButton from '@/components/atoms/submitButton';
import PatientVoiceTrainingTable from '@/components/molecules/patientVoiceTrainingTable';
import DoctorSidebar from '@/components/molecules/doctorSidebar';
import RadarChart from '@/components/atoms/radarChart';
import usePatientTrainingStore from '@/store/patientTrainingInformationStore';

// 간소화된 환자 프로필 타입
interface PatientProfile {
  account_id: number;
  full_name: string;
}

import useSelectedPatientStore from '@/store/selectedPatientStore';

const doctorTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '아/어 발성', path: '/doctor/datatable/ah' },
  { label: '문장 발성', path: '/doctor/datatable/sentence' },
  { label: '개인정보', path: '/doctor/profile' },
];

export default function DoctorDashboardPage() {
  const router = useRouter();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;
  const { userData, setUser } = useUserStore();
  const { voiceData, loading, error, reset, fetchedNoDataForPatient } = usePatientTrainingStore();
  const { selectedPatient, setSelectedPatient, clearSelectedPatient } = useSelectedPatientStore();

  // onSelectPatient 콜백을 useCallback으로 고정
  const handleSelectPatient = useCallback((id: number | null, name: string) => {
    console.log('▶️ 환자 선택됨:', id, name);
    if (id !== null) {
      setSelectedPatient({ account_id: id, full_name: name });
    } else {
      clearSelectedPatient(); // 환자 선택 해제 시 store 리셋
      reset(); // 환자 선택 해제 시 store 리셋
    }
  }, [clearSelectedPatient, reset, setSelectedPatient]);

  // 사용자 프로필 로드
  useEffect(() => {
    const fetchProfile = async () => {
      const token = localStorage.getItem('access_token');
      if (!token) {
        router.push('/');
        return;
      }
      if (!userData) {
        const res = await fetch(`${beApiUrl}/users/profile`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) setUser(await res.json());
      }
    };
    fetchProfile();
  }, [beApiUrl, router, setUser, userData]);
  

  // 환자 연결 신청 페이지 이동
  const handleRequestConnection = async () => {
    await router.push('/doctor/connection');
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', padding: '1rem' }}>
      {/* 헤더 */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>{userData?.full_name ?? '의사'}님, 안녕하세요!</h1>
        <LogoutButton />
      </header>

      {/* 네비게이션 */}
      <NavBar tabs={doctorTabs} />

      {/* 환자 연결 신청 버튼 */}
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

      {/* 사이드바 + 메인 영역 */}
      <div style={{ display: 'flex', gap: '2rem', alignItems: 'flex-start' }}>
        {/* 드래그 가능한 환자 사이드바 */}
        <DoctorSidebar onSelectPatient={handleSelectPatient} />

        {/* 메인: 선택된 환자의 음성 데이터 테이블 */}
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
                    <RadarChart data1={voiceData[0]} data2={voiceData[1]} />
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