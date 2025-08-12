// app/doctor/datatable/ah/page.tsx
'use client';

import React, { useEffect, useState, useCallback, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { format, parseISO } from 'date-fns';
import useUserStore from '@/store/userStore';

import SubmitButton from '@/components/atoms/submitButton';
import PatientVoiceTrainingTable from '@/components/molecules/patientVoiceTrainingTable';
import PatientVoiceComparisonChart from '@/components/molecules/patientVoiceComparisonChart';
import PatientDataFilter from '@/components/molecules/patientDataFilter';
import DoctorLayout from '@/components/templates/doctorLayout';

import usePatientTrainingStore from '@/store/patientTrainingInformationStore';
import useSelectedPatientStore from '@/store/selectedPatientStore';
import styles from './doctorAhDatatable.module.css';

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
    <DoctorLayout onSelectPatient={handleSelectPatient}>
      <header className={styles.header}>
        <h1 className={styles.title}>
          {userData?.full_name ?? '의사'}님, 안녕하세요!
        </h1>
      </header>
      <div className={styles.datatableContainer}>

        <section className={styles.content}>
          {selectedPatient ? (
            <>
              <div className={styles.patientInfo}>
                <h2 className={styles.patientTitle}>
                  {selectedPatient.full_name}님의 MPT 훈련 데이터
                </h2>
              </div>

              {loading && (
                <div className={styles.loadingMessage}>
                  <p>로딩 중…</p>
                </div>
              )}

              {error && (
                <div className={styles.errorMessage}>
                  <p>{error}</p>
                </div>
              )}

              {!loading && !error && (
                fetchedNoDataForPatient[selectedPatient.account_id] || ahData.length === 0 ? (
                  <div className={styles.noDataMessage}>
                    <p>훈련 정보가 없습니다.</p>
                  </div>
                ) : (
                  <div className={styles.dataContent}>
                    <div className={styles.filterSection}>
                      <PatientDataFilter
                        availableDates={availableDates}
                        selectedDateRange={selectedDateRange}
                        selectedDates={selectedDates}
                        onDateRangeChange={handleDateRangeChange}
                        onDateSelection={handleDateSelection}
                        onResetFilters={resetFilters}
                        title="데이터 필터"
                      />
                    </div>

                    <div className={styles.tableSection}>
                      <h3 className={styles.sectionTitle}>훈련 데이터 테이블</h3>
                      <PatientVoiceTrainingTable data={displayData} />
                    </div>

                    <div className={styles.chartSection}>
                      <h3 className={styles.sectionTitle}>비교 분석 차트</h3>
                      <div className={styles.chartContainer}>
                        <PatientVoiceComparisonChart data={displayData} />
                      </div>
                    </div>
                  </div>
                )
              )}
            </>
          ) : (
            <div className={styles.selectPatientMessage}>
              <p>환자를 선택해주세요.</p>
            </div>
          )}
        </section>
      </div>
    </DoctorLayout>
  );
}