'use client';

import { useState } from 'react';
import MyCalendar from '../atoms/calendar';

export default function CalendarPage() {
  // JS의 Date 객체는 월이 0부터 시작해서 지금 불편하다.
  // 나중에 처리하는 함수 만들어서 넣자.
  const [trainedDates] = useState([
    new Date(2025, 7, 1),
    new Date(2025, 7, 2),
    new Date(2025, 7, 3),
    new Date(2025, 7, 4),
    new Date(2025, 7, 10),
    new Date(2025, 7, 11),
  ]);

  const [reservedDates, setReservedDates] = useState([
    new Date(2025, 7, 4),
    new Date(2025, 7, 10),
  ]);

  const toggleReserve = (date: Date) => {
    setReservedDates((prev) => {
      const isReserved = prev.some((d) => d.toDateString() === date.toDateString());

      if (isReserved) {
        console.log(`${date.toLocaleDateString()}의 예약이 취소되었습니다`);
        return prev.filter((d) => d.toDateString() !== date.toDateString());
      } else {
        console.log(`${date.toLocaleDateString()}의 예약이 추가되었습니다`);
        return [...prev, date];
      }
    });
  };

  return (
    <div className="p-6">
      <MyCalendar
        trainedDates={trainedDates}
        reservedDates={reservedDates}
        onToggleReserve={toggleReserve}
      />
    </div>
  );
}
