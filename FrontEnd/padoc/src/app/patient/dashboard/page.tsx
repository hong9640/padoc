'use client';

import React from 'react';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore'; // userStore를 가져옵니다.

// 네비게이션 탭 목록
const patientTabs = [
  { label: '대시보드', path: '/patient/dashboard' },
  { label: '개인정보', path: '/patient/profile' },
];

export default function DashboardPage() {
  // 전역 스토어에서 직접 userData를 가져옵니다.
  const { userData } = useUserStore();

  // --- 데이터 확인용 로그 추가 ---
  console.log('User data from store in dashboard:', userData);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        {/* 스토어에 userData가 있으면 이름을 보여주고, 없으면 기본 메시지를 보여줍니다. */}
        {userData ? (
          <h1>{userData.full_name}님, 안녕하세요!</h1>
        ) : (
          <h1>환자 대시보드</h1>
        )}
        <LogoutButton />
      </div>

      <NavBar tabs={patientTabs} />

      <div style={{ marginTop: '1rem' }}>
        <p>이곳에 대시보드 관련 내용을 표시합니다.</p>
        <p>사용자 정보가 표시되지 않는다면, 로그인 로직에 사용자 정보를 가져와 전역 스토어에 저장하는 기능이 구현되었는지 확인해주세요.</p>
      </div>
    </div>
  );
}