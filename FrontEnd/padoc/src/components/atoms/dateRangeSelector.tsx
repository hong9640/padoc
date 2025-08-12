'use client';

import React, { useState } from 'react';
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
  const startOfPrevMonth = startOfMonth(subMonths(new Date(), 1));
  const endOfNextMonth = endOfMonth(addMonths(new Date(), 1));

  const defaultStart = format(startOfPrevMonth, 'yyyy-MM-dd');
  const defaultEnd = format(endOfNextMonth, 'yyyy-MM-dd');

  const [startDate, setStartDate] = useState(defaultStart);
  const [endDate, setEndDate] = useState(defaultEnd);

  const handleApply = () => {
    if (startDate && endDate && startDate <= endDate) {
      onChange(startDate, endDate);
    }
  };

  return (
    <div className="flex flex-col items-center gap-4 p-4 border rounded-md" style={{
      backgroundColor: 'var(--card)',
      borderColor: 'var(--border)',
      color: 'var(--text)'
    }}>
      <div className="flex flex-wrap gap-4 items-center">
        <div className="flex gap-2 items-center">
          <label htmlFor="start-date" style={{ color: 'var(--text)' }}>탐색 시작일:</label>
          <input
            id="start-date"
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            min={minDate}
            max={defaultEnd}
            className="border rounded px-2 py-1"
            style={{
              backgroundColor: 'var(--card)',
              borderColor: 'var(--border)',
              color: 'var(--text)'
            }}
          />
        </div>
        <div className="flex gap-2 items-center">
          <label htmlFor="end-date" style={{ color: 'var(--text)' }}>탐색 종료일:</label>
                      <input
              id="end-date"
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              min={startDate || minDate}
              max={defaultEnd}
              className="border rounded px-2 py-1"
              style={{
                backgroundColor: 'var(--card)',
                borderColor: 'var(--border)',
                color: 'var(--text)'
              }}
            />
        </div>
      </div>
      <button
        onClick={handleApply}
        className="px-6 py-2 bg-green-600 text-white rounded hover:bg-green-700 w-full cursor-pointer"
      >
        적용
      </button>
    </div>
  );
}