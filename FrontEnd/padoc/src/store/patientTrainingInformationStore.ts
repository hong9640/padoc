// store/patientTrainingInformationStore.ts
// 환자의 훈련 데이터(음성)를 관리하는 store
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import useAuthStore from '@/store/authStore';
import { authenticatedGet } from '@/utils/api';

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
  rangeST?: number; // rangeST 필드 추가
}

interface PatientTrainingStore {
  voiceData: VoiceData[];
  loading: boolean;
  error: string | null;
  fetchedNoDataForPatient: { [patientId: number]: boolean };
  fetchVoiceData: (patientId: number, accessToken: string, startDate?: string, endDate?: string) => Promise<void>;
  reset: () => void;
}

const usePatientTrainingStore = create<PatientTrainingStore>()(
  persist(
    (set) => ({
      voiceData: [],
      loading: false,
      error: null,
      fetchedNoDataForPatient: {},
      
      fetchVoiceData: async (patientId, accessToken, startDate, endDate) => {
        set({ loading: true, error: null });
        
        const authStore = useAuthStore.getState();
        if (!authStore.isAuthenticated) {
          set({ loading: false, error: '로그인이 필요합니다.' });
          return;
        }

        const today = new Date();
        const tomorrow = new Date(today.getTime() + 1 * 24 * 60 * 60 * 1000);
        const defaultEndDate = tomorrow.toISOString().slice(0, 10);
        const weekAgo = new Date(today.getTime() - 7 * 24 * 60 * 60 * 1000);
        const defaultStartDate = weekAgo.toISOString().slice(0, 10);

        const finalStartDate = startDate || defaultStartDate;
        const finalEndDate = endDate || defaultEndDate;

        try {
          const { data, error } = await authenticatedGet(
            `/dashboard/doctor/${patientId}?start_date=${finalStartDate}&end_date=${finalEndDate}`
          );

          if (error) {
            throw new Error('음성 데이터 조회 실패');
          }

          const { voices: list } = data as { voices: VoiceData[] };

          if (!list || list.length === 0) {
            set((state) => ({
              voiceData: [],
              loading: false,
              fetchedNoDataForPatient: { ...state.fetchedNoDataForPatient, [patientId]: true },
            }));
            return;
          }

          const sortedList = list.sort((a, b) => 
            new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
          );

          set((state) => ({
            voiceData: sortedList,
            loading: false,
            fetchedNoDataForPatient: { ...state.fetchedNoDataForPatient, [patientId]: false },
          }));
        } catch (e: any) {
          set((state) => ({
            error: e.message,
            loading: false,
            fetchedNoDataForPatient: { ...state.fetchedNoDataForPatient, [patientId]: true },
          }));
        }
      },

      reset: () => set({ voiceData: [], loading: false, error: null, fetchedNoDataForPatient: {} }),
    }),
    {
      name: 'patient-training-storage',
      // loading 상태는 persist하지 않음
      partialize: (state) => ({
        voiceData: state.voiceData,
        fetchedNoDataForPatient: state.fetchedNoDataForPatient,
      }),
    }
  )
);

export default usePatientTrainingStore;
