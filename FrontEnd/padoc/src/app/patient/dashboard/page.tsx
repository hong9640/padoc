'use client';

import React from 'react';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore';
import CalendarPage from '@/components/molecules/calenderMolecule';
import PatientGraphMolecule from '@/components/molecules/patientGraphMolecule';

import styles from './patientDashboard.module.css';


// 네비게이션 탭 목록
const patientTabs = [
  { label: '대시보드', path: '/patient/dashboard' },
  { label: '개인정보', path: '/patient/profile' },
];

export default function DashboardPage() {
  // 전역 스토어에서 직접 userData를 가져옵니다.
  const { userData } = useUserStore();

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