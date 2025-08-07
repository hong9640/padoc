// app/doctor/dashboard/page.tsx
// 이 컴포넌트는 의사 대시보드 페이지를 렌더링합니다.
'use client';

import React, { useEffect, useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import useUserStore from '@/store/userStore';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import SubmitButton from '@/components/atoms/submitButton';
import PatientVoiceTrainingTable from '@/components/molecules/patientVoiceTrainingTable';
import DoctorSidebar from '@/components/molecules/doctorSidebar';

// 간소화된 환자 프로필 타입
interface PatientProfile {
  account_id: number;
  full_name: string;
}

// 음성 훈련 데이터 타입
interface VoiceData {
  voice_id: number;
  patient_id: number;
  related_voice_info_id: number | null;
  file_path: string;
  recording_type: string;
  a_features: {
    jitter: { local: number };
    shimmer: { local: number };
    hnr: number;
    nhr: number;
    f0: number;
    max_f0: number;
    min_f0: number;
  };
  sentence_features: {
    cpp: number;
    csid: number;
  };
  created_at: string;
}

const doctorTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '개인정보', path: '/doctor/profile' },
];

export default function DoctorDashboardPage() {
  const router = useRouter();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;
  const { userData, setUser } = useUserStore();

  // 사이드바에서 선택된 환자
  const [selectedPatient, setSelectedPatient] = useState<PatientProfile | null>(null);
  // 해당 환자의 음성 데이터
  const [voiceData, setVoiceData] = useState<VoiceData[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // onSelectPatient 콜백을 useCallback으로 고정
  const handleSelectPatient = useCallback((id: number | null, name: string) => {
    console.log('▶️ 환자 선택됨:', id, name);
    if (id !== null) {
      setSelectedPatient({ account_id: id, full_name: name });
      setVoiceData([]);
    } else {
      setSelectedPatient(null);
      setVoiceData([]);
    }
  }, []);

  // 사용자 프로필 로드
  useEffect(() => {
    const fetchProfile = async () => {
      const token = localStorage.getItem('access_token');
      if (!token) {
        router.push('/');
        return;
      }
      if (!userData) {
        const res = await fetch(`${beApiUrl}/users/profile`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) setUser(await res.json());
      }
    };
    fetchProfile();
  }, [beApiUrl, router, setUser, userData]);

  // 선택된 환자 변경 시 음성 데이터 로드
  useEffect(() => {
    if (!selectedPatient) {
      setVoiceData([]);
      return;
    }

    const fetchVoice = async () => {
      const token = localStorage.getItem('access_token');
      setLoading(true);
      setError(null);

      // 오늘 날짜와 7일 전 날짜를 ISO(YYYY-MM-DD)로 계산
      const today = new Date();
      const endDate = today.toISOString().slice(0,10);
      const weekAgo = new Date(today.getTime() - 7*24*60*60*1000);
      const startDate = weekAgo.toISOString().slice(0,10);

      try {
        // 쿼리 파라미터로 기간 지정
        const res = await fetch(
          `${beApiUrl}/dashboard/doctor/${selectedPatient.account_id}` +
          `?start_date=${startDate}&end_date=${endDate}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
              'Content-Type': 'application/json'
            }
          }
        );
        if (!res.ok) throw new Error('음성 데이터 조회 실패');

        const list = (await res.json()) as VoiceData[];
        if (list.length === 0) {
          setVoiceData([]);
          return;
        }

        // created_at 기준 최신 한 건만
        const latest = list.reduce((prev, curr) =>
          new Date(curr.created_at) > new Date(prev.created_at) ? curr : prev
        , list[0]);

        // jitter/shimmer 값 꺼내서 로그
        console.log(
          `👉 최신 훈련 데이터 (voice_id=${latest.voice_id}):`,
          `jitter=${latest.a_features.jitter.local}`,
          `shimmer=${latest.a_features.shimmer.local}`
        );

        // 테이블에는 단 한 건만 전달
        setVoiceData([latest]);

      } catch (e: any) {
        setError(e.message);
      } finally {
        setLoading(false);
      }
    };

    fetchVoice();
  }, [beApiUrl, selectedPatient]);
  

  // 환자 연결 신청 페이지 이동
  const handleRequestConnection = async () => {
    await router.push('/doctor/connection');
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', padding: '1rem' }}>
      {/* 헤더 */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>{userData?.full_name ?? '의사'}님, 안녕하세요!</h1>
        <LogoutButton />
      </header>

      {/* 네비게이션 */}
      <NavBar tabs={doctorTabs} />

      {/* 환자 연결 신청 버튼 */}
      <SubmitButton
        value='환자 연결 신청'
        onClick={handleRequestConnection}
        height='40px'
        width='100%'
        backgroundColor='#113172'
        color='white'
        fontSize='1rem'
        borderRadius='8px'
        border='none'
      />

      {/* 사이드바 + 메인 영역 */}
      <div style={{ display: 'flex', gap: '2rem', alignItems: 'flex-start' }}>
        {/* 드래그 가능한 환자 사이드바 */}
        <DoctorSidebar onSelectPatient={handleSelectPatient} />

        {/* 메인: 선택된 환자의 음성 데이터 테이블 */}
        <section style={{ flex: 1 }}>
          {selectedPatient ? (
            <>
              <h2 style={{ color: '#113172' }}>{selectedPatient.full_name}님의 훈련 데이터</h2>
              {loading && <p>로딩 중…</p>}
              {error && <p style={{ color: 'red' }}>{error}</p>}
              {!loading && !error && (
                voiceData.length > 0
                  ? <PatientVoiceTrainingTable data={voiceData} />
                  : <p>훈련 정보가 없습니다.</p>
              )}
            </>
          ) : (
            <p>환자를 선택해주세요.</p>
          )}
        </section>
      </div>
    </div>
  );
}
