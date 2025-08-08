// app/doctor/datatable/page.tsx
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

// 간소화된 환자 프로필 타입
interface PatientProfile {
  account_id: number;
  full_name: string;
}

import usePatientTrainingStore, { VoiceData } from '@/store/patientTrainingInformationStore';
import useSelectedPatientStore from '@/store/selectedPatientStore';

const doctorTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '상세지표', path: '/doctor/datatable'},
  { label: '개인정보', path: '/doctor/profile' },
];

export default function DoctorDatatablePage() {
  const router = useRouter();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;
  const { userData, setUser } = useUserStore();
  const { voiceData, loading, error, reset, fetchedNoDataForPatient } = usePatientTrainingStore();
  const { selectedPatient, setSelectedPatient, clearSelectedPatient } = useSelectedPatientStore();

  // 공통 필터 상태
  const [selectedDateRange, setSelectedDateRange] = useState<{ start: string; end: string } | null>(null);
  const [selectedDates, setSelectedDates] = useState<string[]>([]);

  // 데이터를 날짜별로 정렬하고 최근 7개만 가져오기
  const sortedData = useMemo(() => {
    return voiceData
      .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
      .slice(0, 7);
  }, [voiceData]);

  // 사용 가능한 날짜들 (중복 제거)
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

  // 선택된 날짜 범위에 따라 데이터 필터링
  const filteredDataByRange = useMemo(() => {
    if (!selectedDateRange) return sortedData;
    
    return sortedData.filter(item => {
      try {
        const itemDate = format(parseISO(item.created_at), 'yyyy-MM-dd');
        return itemDate >= selectedDateRange.start && itemDate <= selectedDateRange.end;
      } catch (error) {
        console.error('날짜 필터링 오류:', item.created_at, error);
        return false;
      }
    });
  }, [sortedData, selectedDateRange]);

  // 선택된 날짜들에 따라 데이터 필터링
  const filteredDataByDates = useMemo(() => {
    if (selectedDates.length === 0) return sortedData;
    
    return sortedData.filter(item => {
      try {
        const itemDate = format(parseISO(item.created_at), 'yyyy-MM-dd');
        return selectedDates.includes(itemDate);
      } catch (error) {
        console.error('날짜 필터링 오류:', item.created_at, error);
        return false;
      }
    });
  }, [sortedData, selectedDates]);

  // 최종 표시할 데이터 결정
  const displayData = selectedDates.length > 0 ? filteredDataByDates : 
                     selectedDateRange ? filteredDataByRange : 
                     sortedData;

  // 날짜 범위 변경 핸들러
  const handleDateRangeChange = useCallback((startDate: string, endDate: string) => {
    setSelectedDateRange({ start: startDate, end: endDate });
    setSelectedDates([]); // 날짜 범위 선택 시 개별 날짜 선택 해제
  }, []);

  // 개별 날짜 선택 핸들러
  const handleDateSelection = useCallback((dates: string[]) => {
    setSelectedDates(dates);
    setSelectedDateRange(null); // 개별 날짜 선택 시 날짜 범위 해제
  }, []);

  // 필터 초기화
  const resetFilters = useCallback(() => {
    setSelectedDateRange(null);
    setSelectedDates([]);
  }, []);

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
                     {/* 공통 필터 */}
                     <PatientDataFilter
                       availableDates={availableDates}
                       selectedDateRange={selectedDateRange}
                       selectedDates={selectedDates}
                       onDateRangeChange={handleDateRangeChange}
                       onDateSelection={handleDateSelection}
                       onResetFilters={resetFilters}
                       title="환자 데이터 필터"
                     />
                     
                                           {/* 테이블과 차트에 필터링된 데이터 전달 */}
                      <PatientVoiceTrainingTable data={displayData} />
                      <PatientVoiceComparisonChart data={displayData} />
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
