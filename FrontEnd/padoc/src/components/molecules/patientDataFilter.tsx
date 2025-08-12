'use client';

import React, { useState, useCallback } from 'react';
import DateRangeSelector from '@/components/atoms/dateRangeSelector';
import DateSelector from '@/components/atoms/dateSelector';

interface PatientDataFilterProps {
  availableDates: string[];
  selectedDateRange: { start: string; end: string } | null;
  selectedDates: string[];
  onDateRangeChange: (startDate: string, endDate: string) => void;
  onDateSelection: (dates: string[]) => void;
  onResetFilters: () => void;
  title?: string;
}

export default function PatientDataFilter({
  availableDates,
  selectedDateRange,
  selectedDates,
  onDateRangeChange,
  onDateSelection,
  onResetFilters,
  title = "데이터 필터"
}: PatientDataFilterProps) {
  const [showDateRangeSelector, setShowDateRangeSelector] = useState(false);

  return (
    <div className="mb-6 p-4 rounded-lg" style={{
      backgroundColor: 'var(--bg-light)',
      color: 'var(--text)'
    }}>
      <div className="flex flex-wrap gap-4 items-center justify-between mb-4">
        <h3 className="text-lg font-semibold" style={{ color: 'var(--text)' }}>{title}</h3>
        <div className="flex gap-2">
          <button
            onClick={() => setShowDateRangeSelector(!showDateRangeSelector)}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            {showDateRangeSelector ? '날짜 범위 숨기기' : '날짜 범위 선택'}
          </button>
          <button
            onClick={onResetFilters}
            className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
          >
            필터 초기화
          </button>
        </div>
      </div>

      {/* 날짜 범위 선택기 */}
      {showDateRangeSelector && (
        <div className="mb-4">
          <DateRangeSelector
            onChange={onDateRangeChange}
          />
        </div>
      )}

      {/* 개별 날짜 선택기 */}
      <div>
        <h4 className="text-sm font-medium mb-2" style={{ color: 'var(--text)' }}>개별 날짜 선택:</h4>
        <DateSelector
          availableDates={availableDates}
          selectedDates={selectedDates}
          onChange={onDateSelection}
        />
      </div>

      {/* 현재 필터 상태 표시 */}
      <div className="text-sm" style={{ color: 'var(--text-light)' }}>
        {selectedDateRange && (
          <p>선택된 날짜 범위: {selectedDateRange.start} ~ {selectedDateRange.end}</p>
        )}
        {selectedDates.length > 0 && (
          <p>선택된 날짜: {selectedDates.join(', ')}</p>
        )}
      </div>
    </div>
  );
}
