'use client';

import React, { useMemo, useState } from 'react';
import PatientGameGraph, { PatientGameData } from '@/components/atoms/patientGameGraph';
import DateSelector from '@/components/atoms/dateSelector';
import Container from '../atoms/container';
import Text from '../atoms/text';

export default function PatientGraphMolecule() {
  const allData: PatientGameData[] = [
    { avg_score: 88, progress: 'level1', date: '2025-08-01T00:00:00Z' },
    { avg_score: 75, progress: 'level2', date: '2025-08-02T00:00:00Z' },
    { avg_score: 92, progress: 'level2', date: '2025-08-03T00:00:00Z' },
    { avg_score: 60, progress: 'level3', date: '2025-08-04T00:00:00Z' },
    { avg_score: 83, progress: 'level4', date: '2025-08-05T00:00:00Z' },
    { avg_score: 67, progress: 'level4', date: '2025-08-06T00:00:00Z' },
    { avg_score: 74, progress: 'level5', date: '2025-08-07T00:00:00Z' },
    { avg_score: 91, progress: 'level5', date: '2025-08-08T00:00:00Z' }, // 가장 최신
  ];

  // all data : 오늘부터 7개 채워질때까지?
  // 앞 뒤 한달 데이터 받을 때 같이 받고, if (length < 7) 아면 그냥 훈련 데이터 전체 다 가져오기

  // 날짜 내림차순 정렬
  const sorted = useMemo(() => {
    return [...allData].sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
  }, [allData]);

  const [selectedDate, setSelectedDate] = useState<string>(sorted[0].date); // 최신 날짜로 초기화

  // 선택된 날짜 기준으로 7개만 추출
  const filteredData = useMemo(() => {
    const startIndex = sorted.findIndex((d) => d.date === selectedDate);
    const sliced = sorted.slice(startIndex, startIndex + 7);
    return [...sliced].sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime());
  }, [selectedDate, sorted]);

  return (
    <div
      className="h-full flex flex-col items-center justify-center bg-gray-50 p-6 box-border"
    >
      <Container className="flex flex-col items-center">
        <p className="flex flex-col items-center">훈련 데이터가 있는 날짜</p>
      <DateSelector
        availableDates={sorted.map((d) => d.date)}
        selectedDate={selectedDate}
        onChange={setSelectedDate}
      />

      <div className="flex flex-col items-center" style={{ width: '100%', maxWidth: '400px', height: '300px' }}>
        <PatientGameGraph data={filteredData} />
      </div>
      </Container>
    </div>
  );
}
