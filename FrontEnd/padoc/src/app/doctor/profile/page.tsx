'use client';

import React from 'react';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore';

const doctorTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '개인정보', path: '/doctor/profile' },
];

export default function ProfilePage() {
  const { userData } = useUserStore();

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        {userData ? (
          <h1>{userData.full_name}님의 프로필</h1>
        ) : (
          <h1>개인정보</h1>
        )}
        <LogoutButton />
      </div>

      <NavBar tabs={doctorTabs} />

      <div style={{ marginTop: '1rem', padding: '1rem', backgroundColor: '#f9f9f9', borderRadius: '8px' }}>
        <h2>사용자 정보</h2>
        {userData ? (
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
