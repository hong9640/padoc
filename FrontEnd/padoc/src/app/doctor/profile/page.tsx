'use client';

import React from 'react';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore';
import MoveButton from '@/components/atoms/moveButton';
import Link from 'next/link';

// 네비게이션 탭 목록 (대시보드와 동일하게 사용)
const patientTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '아/어 발성', path: '/doctor/datatable/ah' },
  { label: '문장 발성', path: '/doctor/datatable/sentence' },
  { label: '개인정보', path: '/doctor/profile' },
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

      <div style={{ marginTop: '1rem', padding: '1rem', backgroundColor: 'white', borderRadius: '8px' }}>
        <h2>사용자 정보</h2>
        {userData ? (
          <div>
            <div style={{ backgroundColor:'#f9f9f9', margin:'1rem' }}>
              <ul>
                {Object.entries(userData).map(([key, value]) => (
                  (key !== 'role' && key !== 'account_id' && key !== 'valid_license_id' && key !== 'is_verified') &&
                  (<li key={key} style={{ padding: '0.5rem 0' }}>
                    <strong style={{ minWidth: '120px', display: 'inline-block' }}>{key}:</strong>
                    <span>{String(value !== null ? value : '입력 정보 없음')}</span>
                  </li>)
                ))}
              </ul>
              <Link href={'/profile/checkpassword'}><MoveButton value='회원 정보 수정' width='auto' /></Link>
            </div>
            <div style={{ backgroundColor:'#f9f9f9', margin:'1rem' }}>
              <Link href={'/doctor/connection'}><MoveButton value='환자 연결 관리 페이지' width='auto' /></Link>
            </div>
          </div>
        )
          :
          (
            <p>사용자 정보를 불러올 수 없습니다. 다시 로그인해주세요.</p>
          )}
      </div>
    </div>
  );
}