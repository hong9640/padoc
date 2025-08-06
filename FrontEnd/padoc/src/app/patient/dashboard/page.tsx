'use client';

import React from 'react';
import NavBar from '@/components/molecules/navBar';
import LogoutButton from '@/components/atoms/logout';
import useUserStore from '@/store/userStore';
import CalendarPage from '@/components/molecules/calenderMolecule';
import PatientGraphMolecule from '@/components/molecules/patientGraphMolecule';
import Container from '@/components/atoms/container';

// 네비게이션 탭 목록
const patientTabs = [
  { label: '대시보드', path: '/patient/dashboard' },
  { label: '개인정보', path: '/patient/profile' },
];

export default function DashboardPage() {
  // 전역 스토어에서 직접 userData를 가져옵니다.
  const { userData } = useUserStore();

  return (
    <Container backgroundColor='beige'>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', backgroundColor: 'whitesmoke' }}>
        {userData ? (
          <h1>{userData.full_name}님, 안녕하세요!</h1>
        ) : (
          <h1>환자 대시보드</h1>
        )}
        <LogoutButton />
      </div>

      <NavBar tabs={patientTabs} />

      <div style={{ backgroundColor: 'whitesmoke' }}>
        <CalendarPage />
      </div>
      <div style={{ backgroundColor: 'whitesmoke' }}>
        <PatientGraphMolecule />
      </div>
    </Container>
  );
}