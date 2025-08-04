import { create } from 'zustand';

interface TestState {
  answers: { [key: string]: string };
  setAnswer: (questionId: string, value: string) => void;
  reset: () => void;
}

const initialState = { answers: {} };

export const useTestStore = create<TestState>((set) => ({
  ...initialState,
  setAnswer: (questionId, value) =>
    set((state) => ({
      answers: {
        ...state.answers,
        [questionId]: value,
      },
    })),
  reset: () => set(initialState),
}));
