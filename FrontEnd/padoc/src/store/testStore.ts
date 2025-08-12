import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface VoiceAhState {
  jitter: {
    local: number;
    rap: number;
    ppq5: number;
    ddp: number;
  };
  shimmer: {
    local: number;
    apq3: number;
    apq5: number;
    apq11: number;
    dda: number;
  };
  hnr: number;
  nhr: number;
  f0: number;
  max_f0: number;
  min_f0: number;
}

interface VoiceSentenceState {
  ai_score: number
}

interface TestState {
  answers: { [key: string]: string };
  voice_ah: VoiceAhState;
  voice_sentence: VoiceSentenceState;
  testMessages: string[];
  normalRange: {
    jitter: {
      local: number;
      rap: number;
      ppq5: number;
      ddp: number;
    };
    shimmer: {
      local: number;
      apq3: number;
      apq5: number;
      apq11: number;
      dda: number;
    };
    hnr: number,
    nhr: number,
    f0: number,
    max_f0: number,
    min_f0: number
  },
  exceedNormalCount: number,
  setAnswer: (questionId: string, value: string) => void;
  setVoiceAh: (value: VoiceAhState) => void;
  setVoiceSentence: (value: VoiceSentenceState) => void;
  setTestMessage: (messages: string[]) => void;
  setExceedNormalCount: (count: number) => void;
  reset: () => void;
}

const initialState = {
  answers: {},
  testMessages: [],
  voice_ah: {
    jitter: {
      local: 0,
      rap: 0,
      ppq5: 0,
      ddp: 0,
    },
    shimmer: {
      local: 0,
      apq3: 0,
      apq5: 0,
      apq11: 0,
      dda: 0,
    },
    hnr: 0,
    nhr: 0,
    f0: 0,
    max_f0: 0,
    min_f0: 0
  },
  normalRange: {
    jitter: {
      local: 0.0067,
      rap: 0.0067,
      ppq5: 0.0067,
      ddp: 0.0067,
    },
    shimmer: {
      local: 0.0068,
      apq3: 0.0068,
      apq5: 0.0068,
      apq11: 0.0068,
      dda: 0.0068,
    },
    hnr: 0.0042,
    nhr: 0.0042,
    f0: 200,
    max_f0: 250,
    min_f0: 150
  },
  voice_sentence: {
    ai_score: 0,
  },
  exceedNormalCount: 0,
};

export const useTestStore = create<TestState>()(
  persist(
    (set) => ({
      ...initialState,
      setAnswer: (questionId, value) =>
        set((state) => ({
          answers: {
            ...state.answers,
            [questionId]: value,
          },
        })),
      setVoiceAh: (value) =>
        set((state) => {
          const exceedNormalCount = Object.keys(value).reduce((count, key) => {
            const keyTyped = key as keyof VoiceAhState;
            if (value[keyTyped] > state.normalRange[keyTyped]) {
              return count + 1;
            }
            return count;
          }, 0);
          return { voice_ah: value, exceedNormalCount };
        }),
      setVoiceSentence: (value) => set({ voice_sentence: value }),
      setTestMessage: (messages) => set({ testMessages: messages }),
      setExceedNormalCount: (count) => set({ exceedNormalCount: count }),
      reset: () => set(initialState),
    }),
    {
      name: 'test-storage',
      // normalRange는 기본값이므로 persist하지 않음
      partialize: (state) => ({
        answers: state.answers,
        voice_ah: state.voice_ah,
        voice_sentence: state.voice_sentence,
        testMessages: state.testMessages,
        exceedNormalCount: state.exceedNormalCount,
      }),
    }
  )
);
