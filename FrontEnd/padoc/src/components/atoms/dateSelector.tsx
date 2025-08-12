'use client';

import React from 'react';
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
    const updated = selectedDates.includes(date)
      ? selectedDates.filter((d) => d !== date)
      : [...selectedDates, date];

    onChange(updated);
  };

  const uniqueDates = [...new Set(availableDates)];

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
      {uniqueDates.map((date) => {
        const isSelected = selectedDates.includes(date);
        const label = new Date(date).toLocaleDateString('ko-KR', {
          year: '2-digit',
          month: '2-digit',
          day: '2-digit',
        }).replace(/\./g, '/').replace(/\s+/g, '').replace(/\/$/, '');

        return (
          <button
            key={date}
            onClick={() => toggleDate(date)}
            style={{
              padding: '6px 12px',
              backgroundColor: isSelected ? 'var(--purple-medium)' : 'var(--purple-light)',
              color: isSelected ? 'var(--text-on-primary)' : 'var(--text)',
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
