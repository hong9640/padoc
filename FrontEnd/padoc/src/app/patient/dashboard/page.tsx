'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore';
import useAuthStore from '@/store/authStore';
import { authenticatedGet } from '@/utils/api';
import CalendarPage from '@/components/molecules/calenderMolecule';
import PatientGraphMolecule from '@/components/molecules/patientGraphMolecule';

import styles from './patientDashboard.module.css';


// 네비게이션 탭 목록
const patientTabs = [
  { label: '대시보드', path: '/patient/dashboard' },
  { label: '개인정보', path: '/patient/profile' },
];

export default function DashboardPage() {
  const router = useRouter();
  const { userData, setUser } = useUserStore();
  const { accessToken, role, isAuthenticated, isInitialized } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);

  // 인증 상태 확인 - 초기화 완료 후에만 실행
  useEffect(() => {
    if (!isInitialized) {
      return; // 아직 초기화되지 않았으면 대기
    }

    // 토큰이 없거나 환자가 아닌 경우 홈으로 리다이렉션
    if (!isAuthenticated) {
      router.push('/');
      return;
    }
    
    if (role !== 'patient') {
      router.push('/');
      return;
    }
    
    setIsLoading(false);
  }, [isAuthenticated, role, router, isInitialized]);

  // 사용자 정보 가져오기
  useEffect(() => {
    const fetchUserProfile = async () => {
      if (!isAuthenticated || !isInitialized) {
        return;
      }
      
      if (!userData) {
        try {
          const { data, error } = await authenticatedGet('/users/profile');
          if (error) {
            router.push('/');
            return;
          }
          setUser(data);
        } catch (error) {
          router.push('/');
        }
      }
    };

    if (isAuthenticated && isInitialized && !isLoading) {
      fetchUserProfile();
    }
  }, [isAuthenticated, isInitialized, userData, setUser, isLoading, router]);

  // 초기화 중이거나 로딩 중이면 로딩 표시
  if (!isInitialized || isLoading) {
    return (
      <main className={styles.page}>
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
          <p>로딩 중...</p>
        </div>
      </main>
    );
  }

  return (
      <main className={styles.page}>
      {/* ✅ surface(흰 프레임) 안의 전역 우측 상단 */}
      <div className={styles.globalLogout}>
        <LogoutButton />
      </div>

      {/* 타이틀 중앙 */}
      <header className={styles.headerBar}>
        <h1 className={styles.title}>
          {userData ? `${userData.full_name}님, 안녕하세요!` : '환자 대시보드'}
        </h1>
      </header>

      {/* 탭만 중앙 */}
      <div
        className={styles.navRow}
        style={{
          display: 'flex',
          justifyContent: 'center',
          marginBottom: '12px',
          maxWidth: '1200px',
          marginInline: 'auto',
        }}
      >
        <nav aria-label="페이지 탭" className={styles.navWrap}>
          <NavBar tabs={patientTabs} />
        </nav>
      </div>

      {/* 본문 그리드 */}
      <section className={styles.grid}>
        {/* 왼쪽: 캘린더 카드 */}
        <section className={`${styles.card} ${styles.calendarCard}`} aria-labelledby="calendar-title">
          <div className={styles.cardHeader}>
            <h2 id="calendar-title" className={styles.sectionTitle}>훈련 캘린더</h2>
            <div className={styles.legend} aria-label="범례">
              <span className={`${styles.legendItem} ${styles.legendTrained}`}>훈련 있음</span>
              <span className={`${styles.legendItem} ${styles.legendReserved}`}>예약됨</span>
            </div>
          </div>
          <div className={styles.cardBody}>
            <CalendarPage />
          </div>
        </section>

        {/* 오른쪽: 그래프 카드 (이제 버튼은 전역 플로팅이므로 제거) */}
        <section className={`${styles.card} ${styles.graphCard}`} aria-labelledby="graph-title">
          <h2 id="graph-title" className={styles.sectionTitle}>훈련 추이</h2>
          <div className={styles.cardBody}>
            <PatientGraphMolecule />
          </div>
        </section>
      </section>
    </main>
  );
}