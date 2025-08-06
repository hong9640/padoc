'use client';

import React from 'react';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore';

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
  role: string;
  [key: string]: any; // 그 외 다른 속성들도 포함할 수 있도록
}

export default function ProfilePage() {
  // 전역 스토어에서 userData를 가져옵니다.
  const { userData } = useUserStore();

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        {/* userData가 있으면 이름을 보여주고, 없으면 기본 메시지를 보여줍니다. */}
        {userData ? (
          <h1>{userData.full_name}님의 프로필</h1>
        ) : (
          <h1>개인정보</h1>
        )}
        <LogoutButton />
      </div>

      <NavBar tabs={patientTabs} />

      <div style={{ marginTop: '1rem', padding: '1rem', backgroundColor: '#f9f9f9', borderRadius: '8px' }}>
        <h2>사용자 정보</h2>
        {userData ? (
          // userData 객체를 보기 좋게 key-value 형태로 출력합니다.
          <ul>
            {Object.entries(userData).map(([key, value]) => (
              <li key={key} style={{ padding: '0.5rem 0' }}>
                <strong style={{ minWidth: '120px', display: 'inline-block' }}>{key}:</strong> 
                <span>{String(value !== null ? value : 'N/A')}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p>사용자 정보를 불러올 수 없습니다. 다시 로그인해주세요.</p>
        )}
      </div>
    </div>
  );
}