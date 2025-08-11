'use client';

import React from 'react';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore';
import MoveButton from '@/components/atoms/moveButton';
import Link from 'next/link';
import DoctorConnectionManager from '@/components/organisms/connectedDoctorList';

import styles from './patientProfile.module.css'

// 네비게이션 탭 목록 (대시보드와 동일하게 사용)
const patientTabs = [
  { label: '대시보드', path: '/patient/dashboard' },
  { label: '개인정보', path: '/patient/profile' },
];

// userData 객체의 타입 정의 (userStore와 일관성 유지)
interface UserData {
  login_id: string;
  full_name: string;
  email: string | null;
  phone_number: string | null;
  address: string | null;
  gender: string | null;
  age: number | null;
  // [key: string]: any; // 그 외 다른 속성들도 포함할 수 있도록
}

export default function ProfilePage() {
  // 전역 스토어에서 userData를 가져옵니다.
  const { userData } = useUserStore();

  // 보기 쉬운 레이블 매핑 (UX 가독성 향상)
  const labelMap: Record<string, string> = {
    login_id: '아이디',
    full_name: '이름',
    email: '이메일',
    phone_number: '전화번호',
    address: '주소',
    gender: '성별',
    age: '나이',
  };

  // 표시 순서 고정
  const fieldOrder: Array<keyof UserData> = [
    'full_name',
    'login_id',
    'gender',
    'email',
    'phone_number',
    'address',
    'age',
  ];

  return (
    <main className={styles.page}>
      {/* ✅ surface(흰 프레임) 안 우측 상단 전역 플로팅 */}
      <div className={styles.globalLogout}>
        <LogoutButton />
      </div>

      {/* 헤더(가운데) */}
      <header
        className={styles.headerBar}
        style={{ display: 'flex', justifyContent: 'center', marginBottom: 12 }}
      >
        <h1 className={styles.title} style={{ margin: 0, textAlign: 'center' }}>
          {userData ? `${userData.full_name}님` : '사용자'}의 프로필
        </h1>
      </header>

      {/* 탭 중앙 (↙︎ 여기서는 로그아웃 제거) */}
      <div
        className={styles.navRow}
        style={{
          display: 'grid',
          gridTemplateColumns: '1fr auto 1fr',
          alignItems: 'center',
          gap: '12px',
          marginBottom: '12px',
        }}
      >
        <div />
        <nav aria-label="페이지 탭" className={styles.navWrap} style={{ gridColumn: 2, justifySelf: 'center' }}>
          <NavBar tabs={patientTabs} />
        </nav>
        {/* ⛔️ 여기 있던 LogoutButton은 제거 */}
        <div className={styles.navActions} style={{ gridColumn: 3, justifySelf: 'end', display: 'flex', gap: '8px' }} />
      </div>

      {/* 본문 */}
      <section className={styles.contentGrid}>
        <section className={styles.card} aria-labelledby="profile-info-title">
          <h2 id="profile-info-title" className={styles.sectionTitle}>사용자 정보</h2>
          {userData ? (
            <>
              <dl className={styles.userList}>
                {fieldOrder.map((field) => {
                  const value = (userData as any)[field];
                  const display = value !== null && value !== '' ? String(value) : '입력 정보 없음';
                  return (
                    <div key={String(field)} className={styles.userRow}>
                      <dt className={styles.term}>{labelMap[field as string] ?? field}</dt>
                      <dd className={styles.desc}>{display}</dd>
                    </div>
                  );
                })}
              </dl>
              <div className={styles.actions}>
                <Link href="/profile/checkpassword" style={{ textDecoration: 'none' }}>
                  <MoveButton value="회원 정보 수정" width="auto" height="3.25rem" fontSize="1.2rem"
                    backgroundColor="#1976D2" color="#FFFFFF" borderRadius="0.75rem" />
                </Link>
              </div>
            </>
          ) : (
            <p className={styles.emptyText}>사용자 정보를 불러올 수 없습니다. 다시 로그인해주세요.</p>
          )}
        </section>

        <section className={styles.card} aria-labelledby="connection-title">
          <div className={styles.cardHeader}>
            <h2 id="connection-title" className={styles.sectionTitle}>의사 연결 관리</h2>
            <div className={styles.badgeRow}>
              <span className={`${styles.badge} ${styles.badgeMuted}`}>연결 요청함</span>
              <span className={`${styles.badge} ${styles.badgePrimary}`}>연결됨</span>
            </div>
          </div>
          <div className={styles.cardBody}>
            <DoctorConnectionManager />
          </div>
        </section>
      </section>
    </main>
  );
}