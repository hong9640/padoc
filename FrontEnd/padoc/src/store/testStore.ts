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
  normalRange: {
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
  normalRange: {
    jitter_local: 0.0067,
    jitter_rap: 0.0067,
    jitter_ppq5: 0.0067,
    jitter_ddp: 0.0067,
    shimmer_local: 0.0648,
    shimmer_apq3: 0.0648,
    shimmer_apq5: 0.0648,
    shimmer_apq11: 0.0648,
    shimmer_dda: 0.0648,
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

export const useTestStore = create<TestState>((set) => ({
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
}));
