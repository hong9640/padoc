// src/app/page.tsx
'use client';

import React from 'react';
import LoginComponent from '@/components/organisms/loginComponent';
import MoveButton from '@/components/atoms/moveButton';
import Link from 'next/link';

export default function Home() {
  return (
    <main
      style={{
        boxSizing: 'border-box',
        // minHeight: '100vh',
        backgroundColor: '#ffffff',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        padding: '2rem',
      }}
    >
      <h1
        style={{
          fontSize: '2.5rem',
          fontWeight: 700,
          color: '#1E3A8A',
          margin: '0 0 0.5rem 0',
          textAlign: 'center',
        }}
      >
        Pakinson Doctor, PaDoc
      </h1>
      <h2
        style={{
          fontSize: '1.25rem',
          color: '#374151',
          margin: '0 0 2rem 0',
          textAlign: 'center',
        }}
      >
        파킨슨병 진단 권유 및 음성 트레이닝 서비스, 파닥입니다.
      </h2>
      <Link href="/test" style={{ textDecoration: 'none' }}>
        <MoveButton
          value="파킨슨 테스트"
          width="20rem"            // 버튼 가로 256px
          height="5rem"          // 버튼 세로 72px
          fontSize="2rem"       // 텍스트 20px
          backgroundColor="#1E3A8A"
          color="#FFFFFF"
          borderRadius="0.75rem"   // 모서리 12px
          margin="1rem 0 0 0"      // 위쪽 여백 16px
        />
      </Link>

      <div style={{ width: '100%', maxWidth: '35rem', marginBottom: '2rem' }}>
        <LoginComponent />
      </div>

      
    </main>
  );
}
