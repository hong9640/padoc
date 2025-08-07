'use client';

import React, { useMemo, useState, useEffect } from 'react';
import PatientGameGraph from '@/components/atoms/patientGameGraph';
import DateSelector from '@/components/atoms/dateSelector';
import Container from '../atoms/container';
import { useTrainStore } from '@/store/trainStore';
import { format } from 'date-fns'
import DateRangeSelector from '../atoms/dateRangeSelector';

export default function PatientGraphMolecule() {
  const trainings = useTrainStore((state) => state.trainings);

  // 날짜 내림차순 정렬
  const sorted = useMemo(() => {
    return [...trainings].sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
  }, [trainings]);

  const [selectedDates, setSelectedDates] = useState<string[]>([]);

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

  return (
    <div className="h-full flex flex-col items-center justify-center bg-gray-50 p-6 box-border">
      <Container className="flex flex-col items-center">
        <DateRangeSelector
          minDate="2025-06-01"
          maxDate={format(new Date(), 'yyyy-MM-dd')}
          onChange={(start, end) => {
            console.log('범위 선택됨:', start, end);
            // store에 없는 범위라면 API 요청 추가
            // store에서 선택된 범위만 필터링해서 그래프에 전달
          }}
        />
        <p className="flex flex-col items-center">훈련 데이터가 있는 날짜</p>
        <DateSelector
          availableDates={reverseSorted.map((d) => format(new Date(d.date), 'yyyy-MM-dd'))}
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
    </div>
  );
}
