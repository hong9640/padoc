// store/patientTrainingInformationStore.ts
// 환자의 훈련 데이터(음성)를 관리하는 store
import { create } from 'zustand';

// 음성 훈련 데이터 타입
export interface VoiceData {
  voice_id: number;
  patient_id: number;
  related_voice_info_id: number | null;
  file_path: string;
  recording_type: string;
  ah_features: {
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
  } | null;
  sentence_features: {
    cpp: number;
    csid: number;
    sampling_data: {
      sampling_rate: number;
      data_points: {
        energe: number;
        frequency: number;
      };
    };
  } | null;
  created_at: string;
}

interface PatientTrainingStore {
  voiceData: VoiceData[];
  loading: boolean;
  error: string | null;
  fetchedNoDataForPatient: { [patientId: number]: boolean }; // New state to track no data
  fetchVoiceData: (patientId: number) => Promise<void>;
  reset: () => void;
}

const usePatientTrainingStore = create<PatientTrainingStore>((set) => ({
  voiceData: [],
  loading: false,
  error: null,
  fetchedNoDataForPatient: {}, // Initialize new state
  
  // 환자 음성 데이터 요청
  fetchVoiceData: async (patientId) => {
    set({ loading: true, error: null });
    const token = localStorage.getItem('access_token');
    if (!token) {
      set({ loading: false, error: '로그인이 필요합니다.' });
      return;
    }

    // Check if we've already fetched and found no data for this patient
    if (usePatientTrainingStore.getState().fetchedNoDataForPatient[patientId] && usePatientTrainingStore.getState().voiceData.length === 0) {
      set({ loading: false });
      return;
    }

    const today = new Date();
    const tomorrow = new Date(today.getTime() + 1 * 24 * 60 * 60 * 1000);
    const endDate = tomorrow.toISOString().slice(0, 10);
    const weekAgo = new Date(today.getTime() - 7 * 24 * 60 * 60 * 1000);
    const startDate = weekAgo.toISOString().slice(0, 10);
    const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;

    try {
      const res = await fetch(
        `${beApiUrl}/dashboard/doctor/${patientId}?start_date=${startDate}&end_date=${endDate}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        }
      );

      if (!res.ok) {
        throw new Error('음성 데이터 조회 실패');
      }

      const { voices: list } = (await res.json()) as { voices: VoiceData[] };

      if (!list || list.length === 0) {
        set((state) => ({
          voiceData: [],
          loading: false,
          fetchedNoDataForPatient: { ...state.fetchedNoDataForPatient, [patientId]: true }, // Mark as no data
        }));
        return;
      }

      // 날짜순으로 정렬 (최신이 먼저 오도록)
      const sortedList = list.sort((a, b) => 
        new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
      );

      set((state) => ({
        voiceData: sortedList,
        loading: false,
        fetchedNoDataForPatient: { ...state.fetchedNoDataForPatient, [patientId]: false }, // Mark as data found
      }));
    } catch (e: any) {
      set((state) => ({
        error: e.message,
        loading: false,
        fetchedNoDataForPatient: { ...state.fetchedNoDataForPatient, [patientId]: true }, // Mark as no data on error
      }));
    }
  },

  // store 리셋
  reset: () => set({ voiceData: [], loading: false, error: null, fetchedNoDataForPatient: {} }),
}));

export default usePatientTrainingStore;