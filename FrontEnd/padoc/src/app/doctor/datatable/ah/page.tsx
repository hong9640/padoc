// app/doctor/datatable/ah/page.tsx
'use client';

import React, { useEffect, useState, useCallback, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { format, parseISO } from 'date-fns';
import useUserStore from '@/store/userStore';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import SubmitButton from '@/components/atoms/submitButton';
import PatientVoiceTrainingTable from '@/components/molecules/patientVoiceTrainingTable';
import DoctorSidebar from '@/components/molecules/doctorSidebar';
import PatientVoiceComparisonChart from '@/components/molecules/patientVoiceComparisonChart';
import PatientDataFilter from '@/components/molecules/patientDataFilter';

import usePatientTrainingStore from '@/store/patientTrainingInformationStore';
import useSelectedPatientStore from '@/store/selectedPatientStore';

const doctorTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '최대발성지속시간(MPT)', path: '/doctor/datatable/ah' },
  { label: '문장 발성', path: '/doctor/datatable/sentence' },
  { label: '개인정보', path: '/doctor/profile' },
];

export default function DoctorAhDatatablePage() {
  console.log('=== DoctorAhDatatablePage 컴포넌트 렌더링 시작 ===');
  const router = useRouter();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;
  const { userData, setUser } = useUserStore();
  const { voiceData, loading, error, reset, fetchedNoDataForPatient, fetchVoiceData } = usePatientTrainingStore();
  const { selectedPatient, setSelectedPatient, clearSelectedPatient } = useSelectedPatientStore();
  const [accessToken, setAccessToken] = useState<string | null>(null);
  
  console.log('컴포넌트 상태:', {
    userData,
    accessToken,
    selectedPatient,
    loading,
    error
  });

  const [selectedDateRange, setSelectedDateRange] = useState<{ start: string; end: string } | null>(null);
  const [selectedDates, setSelectedDates] = useState<string[]>([]);

  // localStorage에서 토큰 가져오기
  useEffect(() => {
    console.log('=== 의사 아 발성 페이지 useEffect 시작 ===');
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('access_token');
      const role = localStorage.getItem('role');
      
      console.log('의사 아 발성 페이지 로드:', { token: !!token, role });
      console.log('토큰 값:', token);
      console.log('역할 값:', role);
      
      setAccessToken(token);
      
      // 토큰이 없거나 의사가 아닌 경우 홈으로 리다이렉션
      if (!token) {
        console.log('❌ 토큰이 없음 - 홈으로 리다이렉션');
        router.push('/');
        return;
      }
      
      if (role !== 'doctor') {
        console.log('❌ 의사가 아님 - 홈으로 리다이렉션');
        console.log('role !== doctor:', role !== 'doctor');
        router.push('/');
        return;
      }
      
      console.log('✅ 인증 통과 - 페이지 렌더링 계속');
    }
    console.log('=== 의사 아 발성 페이지 useEffect 종료 ===');
  }, []); // router 의존성 제거

  useEffect(() => {
    if (selectedPatient && accessToken) {
      fetchVoiceData(selectedPatient.account_id, accessToken, selectedDateRange?.start, selectedDateRange?.end);
    }
  }, [selectedPatient, selectedDateRange, accessToken]); // fetchVoiceData 의존성 제거

  const ahData = useMemo(() => voiceData.filter(d => d.recording_type === 'voice_ah'), [voiceData]);

  const sortedData = useMemo(() => {
    return ahData
      .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
  }, [ahData]);

  const availableDates = useMemo(() => {
    const dates = sortedData.map(item => {
      try {
        return format(parseISO(item.created_at), 'yyyy-MM-dd');
      } catch (error) {
        console.error('날짜 파싱 오류:', item.created_at, error);
        return null;
      }
    }).filter(Boolean) as string[];
    return [...new Set(dates)];
  }, [sortedData]);

  const filteredDataByDates = useMemo(() => {
    if (selectedDates.length === 0) return sortedData;
    return sortedData.filter(item => {
      try {
        const itemDate = format(parseISO(item.created_at), 'yyyy-MM-dd');
        return selectedDates.includes(itemDate);
      } catch (error) {
        return false;
      }
    });
  }, [sortedData, selectedDates]);

  const displayData = selectedDates.length > 0 ? filteredDataByDates : sortedData;

  const handleDateRangeChange = useCallback((startDate: string, endDate: string) => {
    setSelectedDateRange({ start: startDate, end: endDate });
    setSelectedDates([]);
  }, []);

  const handleDateSelection = useCallback((dates: string[]) => {
    setSelectedDates(dates);
    setSelectedDateRange(null);
  }, []);

  const resetFilters = useCallback(() => {
    setSelectedDateRange(null);
    setSelectedDates([]);
  }, []);

  const handleSelectPatient = useCallback((id: number | null, name: string) => {
    if (id !== null) {
      setSelectedPatient({ account_id: id, full_name: name });
    } else {
      clearSelectedPatient();
      reset();
    }
  }, [clearSelectedPatient, reset, setSelectedPatient]);

  useEffect(() => {
    console.log('=== 프로필 fetch useEffect 시작 ===');
    console.log('accessToken:', accessToken);
    console.log('userData:', userData);
    
    const fetchProfile = async () => {
      if (!accessToken) {
        console.log('❌ accessToken이 없음 - 프로필 fetch 건너뜀');
        return; // accessToken이 없으면 프로필 fetch를 건너뛰고 리다이렉션하지 않음
      }
      if (!userData) {
        console.log('🔄 프로필 fetch 시작');
        const res = await fetch(`${beApiUrl}/users/profile`, {
          headers: { Authorization: `Bearer ${accessToken}` }
        });
        if (res.ok) {
          const profileData = await res.json();
          console.log('✅ 프로필 fetch 성공:', profileData);
          setUser(profileData);
        } else {
          console.log('❌ 프로필 fetch 실패:', res.status);
        }
      } else {
        console.log('✅ userData가 이미 있음 - 프로필 fetch 건너뜀');
      }
    };
    fetchProfile();
    console.log('=== 프로필 fetch useEffect 종료 ===');
  }, [beApiUrl, setUser, userData, accessToken]); // router 의존성 제거
  
  const handleRequestConnection = async () => {
    await router.push('/doctor/connection');
  };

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
        backgroundColor='var(--brand-blue)'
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
              <h2 style={{ color: 'var(--brand-blue)' }}>{selectedPatient.full_name}님의 /아/ 발성 훈련 데이터</h2>
              {loading && <p>로딩 중…</p>}
              {error && <p style={{ color: 'red' }}>{error}</p>}
              {!loading && !error && (
                 fetchedNoDataForPatient[selectedPatient.account_id] || ahData.length === 0 ? (
                   <p>훈련 정보가 없습니다.</p>
                 ) : (
                   <div>
                     <PatientDataFilter
                       availableDates={availableDates}
                       selectedDateRange={selectedDateRange}
                       selectedDates={selectedDates}
                       onDateRangeChange={handleDateRangeChange}
                       onDateSelection={handleDateSelection}
                       onResetFilters={resetFilters}
                       title="/아/ 발성 데이터 필터"
                     />
                     
                      <PatientVoiceTrainingTable data={displayData} />
                      <PatientVoiceComparisonChart data={displayData} />
                   </div>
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