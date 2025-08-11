import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface Training {
  avg_score: number;
  progress: string;
  date: string;
}

interface TrainStore {
  trainings: Training[];
  setTrainings: (data: Training[]) => void;
  addTrainings: (data: Training[]) => void; // ✅ 추가
  reset: () => void; // reset 함수 추가
}

export const useTrainStore = create<TrainStore>()(
  persist(
    (set, get) => ({
      trainings: [],
      setTrainings: (data) => set({ trainings: data }),
      addTrainings: (newData) => {
        const existing = get().trainings;
        const combined = [...existing, ...newData];

        // 중복 제거 (날짜 기준)
        const deduplicated = Array.from(
          new Map(combined.map((t) => [t.date, t])).values()
        );

        set({ trainings: deduplicated });
      },
      reset: () => set({ trainings: [] }), // reset 함수 구현
    }),
    {
      name: 'train-storage',
    }
  )
);
