'use client';

import React from 'react';
import DateRangeSelector from '@/components/atoms/dateRangeSelector';
import { useTrainStore } from '@/store/trainStore';
import { format } from 'date-fns';

interface DateSelectorProps {
  availableDates: string[];
  selectedDates: string[];
  onChange: (dates: string[]) => void;
}

export default function DateSelector({
  availableDates,
  selectedDates,
  onChange,
}: DateSelectorProps) {
  const toggleDate = (date: string) => {
    const formattedDate = format(new Date(date), 'yyyy-MM-dd');
    const updated = selectedDates.includes(formattedDate)
      ? selectedDates.filter((d) => d !== formattedDate)
      : [...selectedDates, formattedDate];

    onChange(updated);
  };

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
        const isSelected = selectedDates.includes(date);
        const label = new Date(date).toLocaleDateString('ko-KR', {
          month: '2-digit',
          day: '2-digit',
        });

        return (
          <button
            key={date}
            onClick={() => toggleDate(date)}
            style={{
              padding: '6px 12px',
              backgroundColor: isSelected ? '#6366f1' : '#e0e7ff',
              color: isSelected ? '#fff' : '#555',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              opacity: 1,
            }}
          >
            {label}
          </button>
        );
      })}
    </div>
  );
}
