'use client';

import { useState, useEffect, useCallback } from 'react';
import MyCalendar from '../atoms/calendar';
import { format, getMonth, getYear } from 'date-fns';

// 타입 정의
interface Reservation {
  schedule_id: number;
  date: Date;
}
interface TrainedDataResponse {
  trainings: { avg_score: number; progress: string; date: string }[];
}
interface ReservedDataResponse {
  appointment_dates: { schedule_id: number; date: string }[];
}

export default function CalendarMolecule() {
  const [trainedDates, setTrainedDates] = useState<Date[]>([]);
  const [reservedDates, setReservedDates] = useState<Reservation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentMonth, setCurrentMonth] = useState(new Date());
  const [userRole, setUserRole] = useState<string | null>(null); // userRole 상태 추가

  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  // userRole을 localStorage에서 불러오는 useEffect
  useEffect(() => {
    const role = localStorage.getItem('role'); // localStorage에서 role 가져오기
    setUserRole(role);
  }, []);

  const fetchTrainedDates = useCallback(async (date: Date, accessToken: string) => {
    const firstDay = new Date(date.getFullYear(), date.getMonth() - 1, 1);
    const lastDay = new Date(date.getFullYear(), date.getMonth() + 2, 0);
    const startDate = format(firstDay, 'yyyy-MM-dd');
    const endDate = format(lastDay, 'yyyy-MM-dd');

    const response = await fetch(`${beApiUrl}/dashboard/patient?start_date=${startDate}&end_date=${endDate}`, {
      headers: { 'Authorization': `Bearer ${accessToken}` },
    });
    if (!response.ok) throw new Error('훈련 날짜를 불러오는 데 실패했습니다.');

    const data: TrainedDataResponse = await response.json();
    console.log(`trained data original : ${JSON.stringify(data.trainings)}`);

    // trainings 배열에서 date만 추출해서 Date 객체로 변환
    setTrainedDates(
      (data.trainings || []).map(item => new Date(item.date))
    );
  }, [beApiUrl]);

  const fetchReservedDates = useCallback(async (accessToken: string) => {
    const response = await fetch(`${beApiUrl}/users/schedules`, {
      headers: { 'Authorization': `Bearer ${accessToken}` },
    });
    if (!response.ok) throw new Error('예약 목록을 불러오는 데 실패했습니다.');

    const data: ReservedDataResponse = await response.json();
    setReservedDates((data.appointment_dates || []).map(item => ({
      schedule_id: item.schedule_id,
      date: new Date(item.date + 'T00:00:00'),
    })));
  }, [beApiUrl]);

  useEffect(() => {
    const accessToken = localStorage.getItem('access_token');
    if (!accessToken) {
      setError('로그인이 필요합니다.');
      setLoading(false);
      return;
    }

    const fetchInitialData = async () => {
      try {
        setLoading(true);
        await Promise.all([
          fetchTrainedDates(currentMonth, accessToken),
          fetchReservedDates(accessToken),
        ]);
      } catch (err: any) {
        setError(err.message || '데이터 로딩 중 오류가 발생했습니다.');
      } finally {
        setLoading(false);
      }
    };
    fetchInitialData();
  }, [fetchTrainedDates, fetchReservedDates, currentMonth]);

  const handleMonthChange = ({ activeStartDate }: { activeStartDate: Date | null }) => {
    if (activeStartDate) {
      setCurrentMonth(activeStartDate);
    }
  };

  const toggleReserve = async (date: Date) => {
    const accessToken = localStorage.getItem('access_token');
    if (!accessToken) {
      setError('예약을 변경하려면 로그인이 필요합니다.');
      return;
    }

    const reservation = reservedDates.find((r) => r.date.getTime() === date.getTime());

    try {
      if (reservation) {
        const response = await fetch(`${beApiUrl}/users/schedules/${reservation.schedule_id}`, {
          method: 'DELETE',
          headers: { 'Authorization': `Bearer ${accessToken}` },
        });
        if (!response.ok) throw new Error('예약 취소에 실패했습니다.');
        setReservedDates((prev) => prev.filter((r) => r.schedule_id !== reservation.schedule_id));
      } else {
        const dateString = format(date, 'yyyy-MM-dd');
        const response = await fetch(`${beApiUrl}/users/schedules`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${accessToken}` },
          body: JSON.stringify({ date: dateString }),
        });
        if (!response.ok) throw new Error('예약에 실패했습니다.');
        await fetchReservedDates(accessToken); // Re-fetch to get the new reservation with its ID
      }
    } catch (err: any) {
      setError(err.message || '예약 처리 중 오류가 발생했습니다.');
    }
  };

  const trainedCountInMonth = trainedDates.filter(
    (d) => getYear(d) === getYear(currentMonth) && getMonth(d) === getMonth(currentMonth)
  ).length;

  const reservedInMonth = reservedDates
    .filter((r) => getYear(r.date) === getYear(currentMonth) && getMonth(r.date) === getMonth(currentMonth))
    .sort((a, b) => a.date.getTime() - b.date.getTime());

  if (loading) return <div>캘린더 데이터를 불러오는 중입니다...</div>;
  if (error) return <div>오류: {error}</div>;

  return (
    <div className="p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
      <div className="md:col-span-2">
        <MyCalendar
          trainedDates={trainedDates}
          reservedDates={reservedDates.map(r => r.date)}
          onToggleReserve={toggleReserve}
          activeStartDate={currentMonth}
          onActiveStartDateChange={handleMonthChange}
        />
      </div>
      <div className="space-y-4">
        <div className="bg-white p-4 rounded-lg shadow">
          <h3 className="font-bold text-lg mb-2">이번 달 훈련 횟수</h3>
          <p className="text-xl">{trainedCountInMonth}회</p>
        </div>
        {userRole === 'patient' && ( // userRole이 'patient'일 때만 렌더링
          <div className="bg-white p-4 rounded-lg shadow">
            <h3 className="font-bold text-lg mb-2">이번 달 방문 예약</h3>
            {reservedInMonth.length > 0 ? (
              <ul className="space-y-2">
                {reservedInMonth.map((r) => (
                  <li key={r.schedule_id} className="text-sm">
                    {format(r.date, 'M월 d일 (eee)')}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-gray-500">예정된 방문이 없습니다.</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
