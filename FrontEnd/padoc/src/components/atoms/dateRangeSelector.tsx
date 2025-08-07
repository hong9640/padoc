'use client';

import React, { useState, useEffect } from 'react';
import { format, startOfMonth, endOfMonth, subMonths, addMonths } from 'date-fns';

interface DateRangeSelectorProps {
  minDate?: string;
  maxDate?: string;
  onChange: (startDate: string, endDate: string) => void;
}

export default function DateRangeSelector({
  minDate,
  maxDate,
  onChange,
}: DateRangeSelectorProps) {
  const startOfPrevMonth = startOfMonth(subMonths(new Date(), 1)); // 이전달 1일
  const endOfNextMonth = endOfMonth(addMonths(new Date(), 1));     // 다음달 마지막일

  const defaultStart = format(startOfPrevMonth, 'yyyy-MM-dd');
  const defaultEnd = format(endOfNextMonth, 'yyyy-MM-dd');

  const [startDate, setStartDate] = useState(defaultStart);
  const [endDate, setEndDate] = useState(defaultEnd);

  // mount 시 자동 호출
  useEffect(() => {
    onChange(defaultStart, defaultEnd);
  }, [onChange, defaultStart, defaultEnd]);

  const handleStartChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setStartDate(value);
    if (endDate && value <= endDate) {
      onChange(value, endDate);
    }
  };

  const handleEndChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setEndDate(value);
    if (startDate && startDate <= value) {
      onChange(startDate, value);
    }
  };

  return (
    <div className="flex flex-col items-center gap-2 mb-4">
      <div className="flex gap-2 items-center">
        <label htmlFor="start-date">탐색 시작일:</label>
        <input
          id="start-date"
          type="date"
          value={startDate}
          onChange={handleStartChange}
          min={minDate}
          max={defaultEnd}
          className="border rounded px-2 py-1"
        />
      </div>
      <div className="flex gap-2 items-center">
        <label htmlFor="end-date">탐색 종료일:</label>
        <input
          id="end-date"
          type="date"
          value={endDate}
          onChange={handleEndChange}
          min={minDate}
          max={defaultEnd}
          className="border rounded px-2 py-1"
        />
      </div>
    </div>
  );
}
