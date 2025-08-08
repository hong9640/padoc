import { create } from 'zustand';

interface PatientProfile {
  account_id: number;
  full_name: string;
}

interface SelectedPatientStore {
  selectedPatient: PatientProfile | null;
  setSelectedPatient: (patient: PatientProfile | null) => void;
  clearSelectedPatient: () => void;
}

const useSelectedPatientStore = create<SelectedPatientStore>((set) => ({
  selectedPatient: null,
  setSelectedPatient: (patient) => set({ selectedPatient: patient }),
  clearSelectedPatient: () => set({ selectedPatient: null }),
}));

export default useSelectedPatientStore;
