'use client';

import { useState, useEffect } from 'react';
import MyCalendar from '../atoms/calendar';

// API 응답 및 상태 관리에 사용할 타입 정의
interface Reservation {
  schedule_id: number;
  date: Date;
}

interface TrainedDataResponse {
  dates: string[];
}

interface ReservedDataResponse {
  appointment_dates: { schedule_id: number; date: string }[];
}

export default function CalendarMolecule() {
  const [trainedDates, setTrainedDates] = useState<Date[]>([]);
  const [reservedDates, setReservedDates] = useState<Reservation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  // 예약 목록을 서버로부터 다시 불러와 상태를 업데이트하는 함수
  const fetchReservedDates = async (accessToken: string) => {
    const response = await fetch(`${beApiUrl}/users/schedules`, {
      headers: { 'Authorization': `Bearer ${accessToken}` },
    });
    if (!response.ok) throw new Error('예약 목록을 불러오는 데 실패했습니다.');
    
    const data: ReservedDataResponse = await response.json();
    const newReservedDates = (data.appointment_dates || []).map(item => ({
      schedule_id: item.schedule_id,
      date: new Date(item.date + 'T00:00:00'),
    }));
    setReservedDates(newReservedDates);
  };

  useEffect(() => {
    const fetchInitialData = async () => {
      const accessToken = localStorage.getItem('access_token');
      if (!accessToken) {
        setError('로그인이 필요합니다.');
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        // 훈련 날짜와 예약 날짜를 동시에 불러옵니다.
        const [trainedRes] = await Promise.all([
          fetch(`${beApiUrl}/dashboard/patient`, { headers: { 'Authorization': `Bearer ${accessToken}` } }),
          fetchReservedDates(accessToken) // 예약 목록 불러오기
        ]);

        if (!trainedRes.ok) throw new Error('훈련 날짜를 불러오는 데 실패했습니다.');

        const trainedData: TrainedDataResponse = await trainedRes.json();
        const newTrainedDates = (trainedData.dates || []).map(dateStr => new Date(dateStr + 'T00:00:00'));
        setTrainedDates(newTrainedDates);

      } catch (err: any) {
        setError(err.message || '알 수 없는 오류가 발생했습니다.');
      } finally {
        setLoading(false);
      }
    };

    fetchInitialData();
  }, [beApiUrl]);

  const toggleReserve = async (date: Date) => {
    const accessToken = localStorage.getItem('access_token');
    if (!accessToken) {
      setError('예약을 변경하려면 로그인이 필요합니다.');
      return;
    }

    const reservation = reservedDates.find((r) => r.date.getTime() === date.getTime());

    if (reservation) {
      // --- 예약 취소 로직 (DELETE) ---
      try {
        const response = await fetch(`${beApiUrl}/users/schedules/${reservation.schedule_id}`, {
          method: 'DELETE',
          headers: { 'Authorization': `Bearer ${accessToken}` },
        });

        if (!response.ok) throw new Error('예약 취소에 실패했습니다.');

        // 성공 시, 목록에서 해당 예약을 즉시 제거하여 빠른 UI 반응성을 제공
        setReservedDates((prev) => prev.filter((r) => r.schedule_id !== reservation.schedule_id));
        console.log(`${date.toLocaleDateString()} 예약이 취소되었습니다.`);

      } catch (err: any) {
        setError(err.message || '예약 취소 중 오류가 발생했습니다.');
      }
    } else {
      // --- 예약 추가 로직 (POST 후 GET으로 재조회) ---
      try {
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        const dateString = `${year}-${month}-${day}`;

        const postResponse = await fetch(`${beApiUrl}/users/schedules`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${accessToken}` },
          body: JSON.stringify({ date: dateString }),
        });

        if (!postResponse.ok) throw new Error('예약에 실패했습니다.');

        // POST 성공 후, ID를 포함한 전체 목록을 다시 불러와 상태를 동기화합니다.
        await fetchReservedDates(accessToken);
        console.log(`${date.toLocaleDateString()}의 예약이 추가되었습니다.`);

      } catch (err: any) {
        setError(err.message || '예약 처리 중 오류가 발생했습니다.');
      }
    }
  };

  if (loading) return <div>캘린더 데이터를 불러오는 중입니다...</div>;
  if (error) return <div>오류: {error}</div>;

  return (
    <div className="p-6">
      <MyCalendar
        trainedDates={trainedDates}
        reservedDates={reservedDates.map(r => r.date)} // date 객체만 전달
        onToggleReserve={toggleReserve}
      />
    </div>
  );
}
