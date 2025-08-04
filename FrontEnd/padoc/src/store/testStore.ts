import { create } from 'zustand';

interface TestState {
  answers: { [key: string]: string };
  testMessages: string[];
  setAnswer: (questionId: string, value: string) => void;
  reset: () => void;
}

const messages: string[] = [
  "그리워하면 언젠가 만나게되는",
  "사랑했나봐 잊을 수 없나봐",
  "어쩌다 마주친 그대 모습에",
  "눈이 부시게 아름다운 바닷가",
  "내 맘 속에 그대가 분다.",
];

const initialState = { answers: {}, testMessages: [messages[Math.floor(Math.random() * messages.length)]] };

export const useTestStore = create<TestState>((set) => ({
  ...initialState,
  testMessages: [initialState.testMessages[0]],
  setAnswer: (questionId, value) =>
    set((state) => ({
      answers: {
        ...state.answers,
        [questionId]: value,
      },
    })),
  reset: () => set(initialState),
}));
