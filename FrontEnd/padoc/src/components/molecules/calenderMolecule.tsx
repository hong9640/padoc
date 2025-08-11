'use client';

import { useState, useEffect, useCallback } from 'react';
import MyCalendar from '../atoms/calendar';
import { format, getMonth, getYear } from 'date-fns';
import { useTrainStore } from '@/store/trainStore';
import styles from './calenderMolecule.module.css';
import { useRouter } from 'next/navigation';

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

const getDateRangeArray = (start: string, end: string): string[] => {
  const result: string[] = [];
  const current = new Date(start);
  const endDate = new Date(end);

  while (current <= endDate) {
    result.push(format(new Date(current), 'yyyy-MM-dd'));
    current.setDate(current.getDate() + 1);
  }
  return result;
};

export default function CalendarMolecule() {
  const [selectedDates, setSelectedDates] = useState<string[]>([]);
  const [reservedDates, setReservedDates] = useState<Reservation[]>([]);
  const [rangeStart, setRangeStart] = useState<string>('');
  const [rangeEnd, setRangeEnd] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [userRole, setUserRole] = useState<string | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const router = useRouter();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;

  // localStorage에서 토큰과 역할 가져오기
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('access_token');
      const role = localStorage.getItem('role');
      setAccessToken(token);
      setUserRole(role);
    }
  }, []);

  const handleAuthError = async (res: Response) => {
    if (res.status === 401) {
      const text = await res.text();
      // JSON이든 문자열이든 안전하게 검사
      let detail = '';
      try { detail = (JSON.parse(text)?.detail as string) || ''; } catch { detail = text; }

      if (typeof detail === 'string' && detail.includes('Signature has expired')) {
        alert('로그인 세션이 만료되었습니다. 다시 로그인해주세요.');
        localStorage.removeItem('access_token');
        localStorage.removeItem('role');
        localStorage.removeItem('account_id');
        router.replace('/'); // 로그인/홈으로 이동
        throw new Error('SESSION_EXPIRED');
      }
    }
  };

  const fetchReservedDates = useCallback(async (accessToken: string) => {
    const response = await fetch(`${beApiUrl}/users/schedules`, {
      headers: { Authorization: `Bearer ${accessToken}` },
    });
    await handleAuthError(response);

    if (!response.ok) throw new Error('예약 목록을 불러오는 데 실패했습니다.');

    const data: ReservedDataResponse = await response.json();
    setReservedDates(
      (data.appointment_dates || []).map((item) => ({
        schedule_id: item.schedule_id,
        date: new Date(item.date + 'T00:00:00'),
      }))
    );
  }, [beApiUrl]);

  const fetchTrainingsByRange = useCallback(async (start: string, end: string) => {
    if (!accessToken) return;

    const existingDates = useTrainStore.getState().trainings.map((t) =>
      format(new Date(t.date), 'yyyy-MM-dd')
    );
    const neededDates = getDateRangeArray(start, end).filter((date) => !existingDates.includes(date));

    if (neededDates.length === 0) return;

    const response = await fetch(`${beApiUrl}/dashboard/patient?start_date=${start}&end_date=${end}`, {
      headers: { Authorization: `Bearer ${accessToken}` },
    });
    await handleAuthError(response);

    if (!response.ok) {
      console.error('훈련 데이터 fetch 실패:', response.status, await response.text());
      throw new Error('훈련 날짜를 불러오는 데 실패했습니다.');
    }

    const data: TrainedDataResponse = await response.json();
    useTrainStore.getState().addTrainings(data.trainings || []);
  }, [beApiUrl, accessToken]);

  const handleRangeChange = useCallback((start: string, end: string) => {
    setRangeStart(start);
    setRangeEnd(end);

    const updatedTrainings = useTrainStore.getState().trainings;
    const available = updatedTrainings
      .map((t) => format(new Date(t.date), 'yyyy-MM-dd'))
      .filter((date) => date >= start && date <= end);

    setSelectedDates(available);
  }, []);


  useEffect(() => {
    const today = new Date();
    const baseDate = new Date(today.getFullYear(), today.getMonth(), 1); // 이번달 1일 기준
    const start = format(new Date(baseDate.getFullYear(), baseDate.getMonth() - 1, 1), 'yyyy-MM-dd');
    const end = format(new Date(baseDate.getFullYear(), baseDate.getMonth() + 2, 0), 'yyyy-MM-dd'); // 다음다음달 마지막 날

    const run = async () => {
      await fetchTrainingsByRange(start, end); // ❗ 범위 확장된 요청
      const updatedTrainings = useTrainStore.getState().trainings;
      const allDates = updatedTrainings.map((t) => format(new Date(t.date), 'yyyy-MM-dd'));
      setSelectedDates(allDates); // 최초에는 전체 선택
      setRangeStart(start);
      setRangeEnd(end);
    };
    run();
  }, [fetchTrainingsByRange]);

  // 예약 정보는 한 번만 불러옴
  useEffect(() => {
    if (!accessToken) {
      setError('로그인이 필요합니다.');
      setLoading(false);
      return;
    }

    const fetchInitial = async () => {
      try {
        setLoading(true);
        await fetchReservedDates(accessToken);
      } catch (err: any) {
        setError(err.message || '데이터 로딩 중 오류 발생');
      } finally {
        setLoading(false);
      }
    };
    fetchInitial();
  }, [fetchReservedDates, accessToken]);

  const handleMonthChange = ({ activeStartDate }: { activeStartDate: Date | null }) => {
    if (activeStartDate) {
      // setCurrentMonth(activeStartDate); // This state was removed, so this line is removed.
    }
  };

  const toggleReserve = async (date: Date) => {
    if (!accessToken) {
      setError('예약을 변경하려면 로그인이 필요합니다.');
      return;
    }

    const reservation = reservedDates.find((r) => r.date.getTime() === date.getTime());

    try {
      if (reservation) {
        const response = await fetch(`${beApiUrl}/users/schedules/${reservation.schedule_id}`, {
          method: 'DELETE',
          headers: { Authorization: `Bearer ${accessToken}` },
        });
        await handleAuthError(response);
        if (!response.ok) throw new Error('예약 취소에 실패했습니다.');
        setReservedDates((prev) => prev.filter((r) => r.schedule_id !== reservation.schedule_id));
      } else {
        const dateString = format(date, 'yyyy-MM-dd');
        const response = await fetch(`${beApiUrl}/users/schedules`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${accessToken}`,
          },
          body: JSON.stringify({ date: dateString }),
        });
        if (!response.ok) throw new Error('예약에 실패했습니다.');
        const newReservation = await response.json();
        setReservedDates((prev) => [...prev, { schedule_id: newReservation.schedule_id, date: date }]);
      }
    } catch (err: any) {
      setError(err.message || '예약 처리 중 오류가 발생했습니다.');
    }
  };

  const trainedCountInMonth = useTrainStore.getState().trainings
    .map((t) => new Date(t.date))
    .filter(
      (d) => getYear(d) === getYear(new Date()) && getMonth(d) === getMonth(new Date())
    ).length;

  const reservedInMonth = reservedDates
    .filter((r) => getYear(r.date) === getYear(new Date()) && getMonth(r.date) === getMonth(new Date()))
    .sort((a, b) => a.date.getTime() - b.date.getTime());

  if (loading) return <div>캘린더 데이터를 불러오는 중입니다...</div>;
  if (error) return <div>오류: {error}</div>;

  return (
    <div className="p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
      <div className="md:col-span-2">
        <MyCalendar
          trainedDates={selectedDates.map((d) => new Date(d))}
          reservedDates={reservedDates.map((r) => r.date)}
          onToggleReserve={toggleReserve}
          activeStartDate={new Date()} // currentMonth state was removed, so this line is hardcoded
          onActiveStartDateChange={handleMonthChange}
        />
      </div>
      <div className="space-y-4">
        <div className="bg-white p-4 rounded-lg shadow">
          <h3 className="font-bold text-lg mb-2">이번 달 훈련 횟수</h3>
          <p className="text-xl">{trainedCountInMonth}회</p>
        </div>
        {userRole === 'patient' && (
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
