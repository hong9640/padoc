import LoginComponent from '@/components/organisms/loginComponent';
import MoveButton from '@/components/atoms/moveButton';
import Link from 'next/link';

export default function Home() {
  return (
    <main style={{ boxSizing:"border-box", textAlign:"center", backgroundColor: "#e3f2fd", }}>
      <h1>Pakinson Doctor, PaDoc</h1>
      <h2>파킨슨병 진단 권유 및 음성 트레이닝 서비스, 파닥입니다.</h2>
      <LoginComponent />
      <Link href="/test"><MoveButton value='비로그인으로 파킨슨 테스트하기' width='120px' margin="20px" /></Link>
    </main>
  );
}