'use client';

import React, { useMemo, useState, useEffect, useCallback } from 'react';
import PatientGameGraph from '@/components/atoms/patientGameGraph';
import DateSelector from '@/components/atoms/dateSelector';
import Container from '../atoms/container';
import { useTrainStore } from '@/store/trainStore';
import { format } from 'date-fns';
import DateRangeSelector from '../atoms/dateRangeSelector';

export default function PatientGraphMolecule() {
  const trainings = useTrainStore((state) => state.trainings);
  const setTrainings = useTrainStore((state) => state.setTrainings);
  const [accessToken, setAccessToken] = useState<string | null>(null);

  // localStorage에서 토큰 가져오기
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('access_token');
      setAccessToken(token);
    }
  }, []);

  // 날짜 내림차순 정렬
  const sorted = useMemo(() => {
    return [...trainings].sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
  }, [trainings]);

  const [selectedDates, setSelectedDates] = useState<string[]>([]);

  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  const handleRangeChange = useCallback(
    async (start: string, end: string) => {
      if (!accessToken) return;

      try {
        const response = await fetch(`${beApiUrl}/dashboard/patient?start_date=${start}&end_date=${end}`, {
          headers: { Authorization: `Bearer ${accessToken}` },
        });

        if (!response.ok) {
          console.error('훈련 데이터 fetch 실패:', response.status, await response.text());
          throw new Error('훈련 날짜를 불러오는 데 실패했습니다.');
        }

        const data = await response.json();
        const newTrainings = data.trainings || [];
        setTrainings(newTrainings);

        // 새로 불러온 데이터의 모든 날짜를 선택
        const allDates = newTrainings.map((t: any) => format(new Date(t.date), 'yyyy-MM-dd'));
        setSelectedDates(allDates);
      } catch (error) {
        console.error(error);
        setTrainings([]); // 에러 발생 시 데이터 클리어
      }
    },
    [beApiUrl, setTrainings, accessToken]
  );

  // 최초 로딩 시 최신 7개만 선택
  useEffect(() => {
    if (sorted.length > 0 && selectedDates.length === 0) {
      const initial = sorted.slice(0, 7).map((t) => format(new Date(t.date), 'yyyy-MM-dd'));
      setSelectedDates(initial);
    }
  }, [sorted]);

  const filteredData = useMemo(() => {
    return trainings
      .filter((t) => selectedDates.includes(format(new Date(t.date), 'yyyy-MM-dd')))
      .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime());
  }, [selectedDates, trainings]);

  const reverseSorted = useMemo(() => {
    return [...trainings].sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime());
  }, [trainings]);

  // 실제 훈련 데이터가 있는 날짜만 추출
  const availableDates = useMemo(() => {
    const dates = reverseSorted.map((d) => format(new Date(d.date), 'yyyy-MM-dd'));
    return [...new Set(dates)]; // 중복 제거
  }, [reverseSorted]);

  return (
    <Container className="flex flex-col items-center">
      <DateRangeSelector
        minDate="2025-06-01"
        maxDate={format(new Date(), 'yyyy-MM-dd')}
        onChange={handleRangeChange}
      />
      <p className="flex flex-col items-center">훈련 데이터가 있는 날짜</p>
      <DateSelector
        availableDates={availableDates}
        selectedDates={selectedDates}
        onChange={setSelectedDates}
      />
      <div
        className="flex flex-col items-center"
        style={{ width: '100%', maxWidth: '400px', height: '300px' }}
      >
        {filteredData.length > 0 ? (
          <PatientGameGraph data={filteredData} />
        ) : (
          <p className="text-gray-500 text-sm">선택된 날짜에 훈련 데이터가 없습니다.</p>
        )}
      </div>
    </Container>
  );
}
