'use client';

import React from 'react';

interface DateSelectorProps {
  availableDates: string[]; // 날짜 목록 (ISO string)
  selectedDate?: string; // 지금은 사용하지 않음
  onChange?: (date: string) => void; // 지금은 사용하지 않음
}

export default function DateSelector({ availableDates }: DateSelectorProps) {
  return (
    <div
      style={{
        display: 'flex',
        gap: '8px',
        flexWrap: 'wrap',
        justifyContent: 'center',
        marginBottom: '20px',
      }}
    >
      {availableDates.map((date) => {
        const label = new Date(date).toLocaleDateString('ko-KR', {
          month: '2-digit',
          day: '2-digit',
        });

        return (
          <button
            key={date}
            disabled // 클릭 불가 상태
            style={{
              padding: '6px 12px',
              backgroundColor: '#e0e7ff',
              color: '#555',
              border: 'none',
              borderRadius: '6px',
              cursor: 'not-allowed',
              opacity: 0.6,
            }}
          >
            {label}
          </button>
        );
      })}
    </div>
  );
}
