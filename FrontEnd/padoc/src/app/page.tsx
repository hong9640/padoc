import Link from 'next/link';
import MoveButton from '@/components/atoms/moveButton';
import LoginPage from './login/page';

export default function Home() {
  return (
    <main style={{ boxSizing:"border-box", textAlign:"center" }}>
      <h1>홈입니다</h1>
      <Link href="/test"><MoveButton value='비로그인으로 파킨슨 테스트하기' width='120px'/></Link>
      <Link href="/login"><MoveButton value='로그인하기' width='120px'/></Link>
      <LoginPage />
    </main>
  );
}