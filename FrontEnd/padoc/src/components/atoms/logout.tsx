'use client';

import { useRouter } from 'next/navigation';
import useUserStore from '@/store/userStore'; // userStore를 가져옵니다.
import MoveButton from './moveButton';

export default function LogoutButton() {
  const router = useRouter();
  const clearUser = useUserStore((state) => state.clearUser); // 스토어의 clearUser 액션을 가져옵니다.

  const handleLogout = () => {
    // 1. 전역 상태의 사용자 정보를 초기화합니다.
    clearUser();

    // 2. 로컬 스토리지의 항목들을 제거합니다.
    localStorage.removeItem('access_token');
    localStorage.removeItem('role');
    localStorage.removeItem('account_id');

    // 3. 홈페이지로 리디렉션합니다.
    router.push('/');
  };

  return (
    <MoveButton onClick={handleLogout} value='로그아웃' backgroundColor='red' />
  );
}