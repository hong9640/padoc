import { create } from 'zustand';

interface VoiceAhState {
  jitter_local: number,
  jitter_rap: number,
  jitter_ppq5: number,
  jitter_ddp: number,
  shimmer_local: number,
  shimmer_apq3: number,
  shimmer_apq5: number,
  shimmer_apq11: number,
  shimmer_dda: number,
  hnr: number,
  nhr: number,
  f0: number,
  max_f0: number,
  min_f0: number
}

interface VoiceSentenceState {
  ai_score: number
}

interface TestState {
  answers: { [key: string]: string };
  voice_ah: VoiceAhState;
  voice_sentence: VoiceSentenceState;
  testMessages: string[];
  setAnswer: (questionId: string, value: string) => void;
  setTestMessage: (messages: string[]) => void;
  reset: () => void;
}

const initialState = {
  answers: {},
  testMessages: [],
  voice_ah: {
    jitter_local: 0,
    jitter_rap: 0,
    jitter_ppq5: 0,
    jitter_ddp: 0,
    shimmer_local: 0,
    shimmer_apq3: 0,
    shimmer_apq5: 0,
    shimmer_apq11: 0,
    shimmer_dda: 0,
    hnr: 0,
    nhr: 0,
    f0: 0,
    max_f0: 0,
    min_f0: 0
  },
  voice_sentence: {
    ai_score: 0,
  },
};

export const useTestStore = create<TestState>((set) => ({
  ...initialState,
  setAnswer: (questionId, value) =>
    set((state) => ({
      answers: {
        ...state.answers,
        [questionId]: value,
      },
    })),
  setTestMessage: (messages) => set({ testMessages: messages }),
  reset: () => set(initialState),
}));
