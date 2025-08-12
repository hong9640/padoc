'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore';
import useAuthStore from '@/store/authStore';
import { authenticatedGet } from '@/utils/api';
import MoveButton from '@/components/atoms/moveButton';
import Link from 'next/link';

import styles from './patientProfile.module.css';
import DoctorConnectionManager from '@/components/organisms/connectedDoctorList';

// 네비게이션 탭 목록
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
  const router = useRouter();
  const { userData, setUser } = useUserStore();
  const { isAuthenticated, role, isInitialized } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);

  // 인증 상태 확인 - 초기화 완료 후에만 실행
  useEffect(() => {
    if (!isInitialized) {
      return; // 아직 초기화되지 않았으면 대기
    }

    console.log('환자 프로필 페이지 로드:', { isAuthenticated, role });
    
    // 토큰이 없거나 환자가 아닌 경우 홈으로 리다이렉션
    if (!isAuthenticated) {
      console.log('인증되지 않음 - 홈으로 리다이렉션');
      router.push('/');
      return;
    }
    
    if (role !== 'patient') {
      console.log('환자가 아님 - 홈으로 리다이렉션');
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
          console.error('사용자 정보 가져오기 실패:', error);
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
          marginBottom: 12,
          maxWidth: 1200,
          marginInline: 'auto',
        }}
      >
        <div></div> {/* 왼쪽 여백 */}
        <nav aria-label="페이지 탭" className={styles.navWrap}>
          <NavBar tabs={patientTabs} />
        </nav>
        <div></div> {/* 오른쪽 여백 */}
      </div>

      {/* 본문 */}
      <section className={styles.content}>
        <div className={styles.profileCard}>
          <h2 className={styles.sectionTitle}>사용자 정보</h2>
          {userData ? (
            <div className={styles.profileInfo}>
              {fieldOrder.map((field) => {
                const value = userData[field];
                const label = labelMap[field] || field;
                return (
                  <div key={field} className={styles.infoRow}>
                    <span className={styles.label}>{label}</span>
                    <span className={styles.value}>
                      {value !== null ? String(value) : '입력 정보 없음'}
                    </span>
                  </div>
                );
              })}
            </div>
          ) : (
            <p className={styles.errorMessage}>사용자 정보를 불러올 수 없습니다. 다시 로그인해주세요.</p>
          )}
          
          {userData && (
            <div className={styles.actionButtons}>
              <Link href="/profile/checkpassword">
                <MoveButton value="회원 정보 수정" width="auto" />
              </Link>
            </div>
          )}
        </div>
        <div>
          <DoctorConnectionManager />
        </div>
      </section>
    </main>
  );
}