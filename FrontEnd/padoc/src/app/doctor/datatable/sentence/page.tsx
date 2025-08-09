// app/doctor/datatable/sentence/page.tsx
'use client';

import React, { useEffect, useState, useCallback, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { format, parseISO } from 'date-fns';
import useUserStore from '@/store/userStore';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import SubmitButton from '@/components/atoms/submitButton';
import PatientSentenceTrainingTable from '@/components/molecules/patientSentenceTrainingTable';
import DoctorSidebar from '@/components/molecules/doctorSidebar';
import PatientDataFilter from '@/components/molecules/patientDataFilter';
import SentenceDataChart from '@/components/molecules/SentenceDataChart';

import usePatientTrainingStore, { VoiceData } from '@/store/patientTrainingInformationStore';
import useSelectedPatientStore from '@/store/selectedPatientStore';

const doctorTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '아/어 발성', path: '/doctor/datatable/ah' },
  { label: '문장 발성', path: '/doctor/datatable/sentence' },
  { label: '개인정보', path: '/doctor/profile' },
];

export default function DoctorSentenceDatatablePage() {
  const router = useRouter();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;
  const { userData, setUser } = useUserStore();
  const { voiceData, loading, error, reset, fetchedNoDataForPatient } = usePatientTrainingStore();
  const { selectedPatient, setSelectedPatient, clearSelectedPatient } = useSelectedPatientStore();

  const [selectedDateRange, setSelectedDateRange] = useState<{ start: string; end: string } | null>(null);
  const [selectedDates, setSelectedDates] = useState<string[]>([]);
  const [selectedDataForChart, setSelectedDataForChart] = useState<VoiceData | null>(null);

  const sentenceData = useMemo(() => voiceData.filter(d => d.recording_type === 'voice_sentence'), [voiceData]);

  const sortedData = useMemo(() => {
    return sentenceData
      .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
      .slice(0, 7);
  }, [sentenceData]);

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

  const filteredDataByRange = useMemo(() => {
    if (!selectedDateRange) return sortedData;
    return sortedData.filter(item => {
      try {
        const itemDate = format(parseISO(item.created_at), 'yyyy-MM-dd');
        return itemDate >= selectedDateRange.start && itemDate <= selectedDateRange.end;
      } catch (error) {
        return false;
      }
    });
  }, [sortedData, selectedDateRange]);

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

  const displayData = selectedDates.length > 0 ? filteredDataByDates : 
                     selectedDateRange ? filteredDataByRange : 
                     sortedData;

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
    setSelectedDataForChart(null); // 환자 변경 시 차트 데이터 리셋
  }, [clearSelectedPatient, reset, setSelectedPatient]);

  const handleSelectRowForChart = useCallback((rowData: VoiceData) => {
    setSelectedDataForChart(rowData);
  }, []);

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
              <h2 style={{ color: '#113172' }}>{selectedPatient.full_name}님의 문장 발성 훈련 데이터</h2>
              {loading && <p>로딩 중…</p>}
              {error && <p style={{ color: 'red' }}>{error}</p>}
              {!loading && !error && (
                 fetchedNoDataForPatient[selectedPatient.account_id] || sentenceData.length === 0 ? (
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
                       title="문장 발성 데이터 필터"
                     />
                     
                      <PatientSentenceTrainingTable data={displayData} onSelectRow={handleSelectRowForChart} />
                      <SentenceDataChart data={selectedDataForChart} />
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