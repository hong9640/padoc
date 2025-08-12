// components/templates/doctorLayout.tsx
'use client';

import React, { useState, useEffect } from 'react';
import { usePathname } from 'next/navigation';
import Link from 'next/link';
import DoctorSidebar from '@/components/molecules/doctorSidebar';
import useUserStore from '@/store/userStore';
import styles from './doctorLayout.module.css';

interface DoctorLayoutProps {
  children: React.ReactNode;
  onSelectPatient?: (id: number | null, name: string) => void;
}

export default function DoctorLayout({ children, onSelectPatient }: DoctorLayoutProps) {
  const pathname = usePathname();
  const [isLeftSidebarOpen, setIsLeftSidebarOpen] = useState(true);
  const [isRightSidebarOpen, setIsRightSidebarOpen] = useState(true);
  const { userData } = useUserStore();

  // localStorage에서 사이드바 상태 복원
  useEffect(() => {
    const savedLeftState = localStorage.getItem('doctorLeftSidebarOpen');
    const savedRightState = localStorage.getItem('doctorRightSidebarOpen');
    
    if (savedLeftState !== null) {
      setIsLeftSidebarOpen(JSON.parse(savedLeftState));
    }
    if (savedRightState !== null) {
      setIsRightSidebarOpen(JSON.parse(savedRightState));
    }
  }, []);

  // 사이드바 상태 변경 시 localStorage에 저장
  const handleLeftSidebarToggle = () => {
    const newState = !isLeftSidebarOpen;
    setIsLeftSidebarOpen(newState);
    localStorage.setItem('doctorLeftSidebarOpen', JSON.stringify(newState));
  };

  const handleRightSidebarToggle = () => {
    const newState = !isRightSidebarOpen;
    setIsRightSidebarOpen(newState);
    localStorage.setItem('doctorRightSidebarOpen', JSON.stringify(newState));
  };

  const handleSelectPatient = (id: number | null, name: string) => {
    if (onSelectPatient) {
      onSelectPatient(id, name);
    }
  };

  return (
    <div className={styles.page}>
      {/* 좌측 사이드바 */}
      <div className={`${styles.sidebar} ${isLeftSidebarOpen ? styles.sidebarOpen : styles.sidebarClosed}`}>
        <div className={styles.sidebarHeader}>
          <div className={styles.userInfo}>
            <span className={styles.userName}>{userData?.full_name || '의사'} 님, 환영합니다.</span>
          </div>
          <button 
            className={styles.toggleButton}
            onClick={handleLeftSidebarToggle}
            title={isLeftSidebarOpen ? "사이드바 접기" : "사이드바 펼치기"}
          >
            {isLeftSidebarOpen ? "◀" : "▶"}
          </button>
        </div>
        <nav className={styles.navigation}>
          <Link
            href="/doctor/dashboard"
            className={`${styles.navItem} ${pathname === '/doctor/dashboard' ? styles.active : ''}`}
          >
            <span className={styles.navIcon}>📊</span>
            <span>대시보드</span>
          </Link>
          <Link
            href="/doctor/datatable/ah"
            className={`${styles.navItem} ${pathname === '/doctor/datatable/ah' ? styles.active : ''}`}
          >
            <span className={styles.navIcon}>🎵</span>
            <span>최대발성지속시간(MPT)</span>
          </Link>
          <Link
            href="/doctor/datatable/sentence"
            className={`${styles.navItem} ${pathname === '/doctor/datatable/sentence' ? styles.active : ''}`}
          >
            <span className={styles.navIcon}>📝</span>
            <span>문장 발성</span>
          </Link>
          <Link
            href="/doctor/profile"
            className={`${styles.navItem} ${pathname === '/doctor/profile' ? styles.active : ''}`}
          >
            <span className={styles.navIcon}>👤</span>
            <span>개인정보</span>
          </Link>
        </nav>
      </div>

      {/* 메인 콘텐츠 영역 */}
      <div className={`${styles.mainContent} ${!isLeftSidebarOpen ? styles.mainContentExpanded : ''} ${!isRightSidebarOpen ? styles.mainContentRightClosed : ''}`}>
        {children}
      </div>

      {/* 우측 환자 선택 사이드바 */}
      <div className={`${styles.patientSelectionSection} ${isRightSidebarOpen ? styles.sidebarOpen : styles.sidebarClosed}`}>
        <div className={styles.sidebarHeader}>
          <button 
            className={styles.toggleButton}
            onClick={handleRightSidebarToggle}
            title={isRightSidebarOpen ? "사이드바 접기" : "사이드바 펼치기"}
          >
            {isRightSidebarOpen ? "▶" : "◀"}
          </button>
        </div>
        <DoctorSidebar onSelectPatient={handleSelectPatient} isSidebarOpen={isRightSidebarOpen} />
      </div>
    </div>
  );
}
