import { create } from 'zustand';

// 스토어에서 관리할 상태의 타입을 정의합니다.
interface UserData {
  full_name: string;
  // 필요에 따라 email, role 등 다른 사용자 정보를 추가할 수 있습니다.
}

interface UserState {
  userData: UserData | null;
  setUser: (user: UserData) => void;
  clearUser: () => void;
}

// Zustand 스토어를 생성합니다.
const useUserStore = create<UserState>((set) => ({
  // 초기 상태
  userData: null,

  // 사용자 정보를 상태에 저장하는 액션
  setUser: (user) => set({ userData: user }),

  // 사용자 정보를 초기화하는 액션 (로그아웃 시 사용)
  clearUser: () => set({ userData: null }),
}));

export default useUserStore;
