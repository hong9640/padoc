'use client';

import React, { useMemo, useState } from 'react';
import DoctorDetailGraph from '@/components/atoms/doctorDetailGraph';
import DateSelector from '@/components/atoms/dateSelector';
import Container from '@/components/atoms/container';
import Text from '@/components/atoms/text';

interface VoiceAnalysisData {
  voice_id: number;
  patient_id: number;
  created_at: string;
  a_features: {
    jitter: { [key: string]: number };
    shimmer: { [key: string]: number };
    hnr: number;
    nhr: number;
    f0: number;
    max_f0: number;
    min_f0: number;
  };
  sentence_features: {
    cpp: number;
    csid: number;
    sampling_data: {
      sampling_rate: number;
      data_points: { energy: number; frequency: number }[];
    };
  };
}
const dummyData: VoiceAnalysisData[] = [
  {
    voice_id: 1,
    patient_id: 101,
    created_at: '2024-08-10T12:00:00Z',
    a_features: {
      jitter: { local: 0.01, rap: 0.005, ppq5: 0.006, ddp: 0.004 },
      shimmer: { local: 0.02, apq3: 0.01, apq5: 0.015, apq11: 0.017, dda: 0.008 },
      hnr: 12,
      nhr: 0.02,
      f0: 180,
      max_f0: 200,
      min_f0: 150,
    },
    sentence_features: {
      cpp: 5.6,
      csid: 3.2,
      sampling_data: {
        sampling_rate: 44100,
        data_points: [{ energy: 0.5, frequency: 110 }],
      },
    },
  },
  {
    voice_id: 2,
    patient_id: 101,
    created_at: '2024-08-11T12:00:00Z',
    a_features: {
      jitter: { local: 0.01, rap: 0.005, ppq5: 0.006, ddp: 0.004 },
      shimmer: { local: 0.02, apq3: 0.01, apq5: 0.015, apq11: 0.017, dda: 0.008 },
      hnr: 12,
      nhr: 0.02,
      f0: 180,
      max_f0: 200,
      min_f0: 150,
    },
    sentence_features: {
      cpp: 5.6,
      csid: 3.2,
      sampling_data: {
        sampling_rate: 44100,
        data_points: [{ energy: 0.5, frequency: 110 }],
      },
    },
  },
  {
    voice_id: 3,
    patient_id: 101,
    created_at: '2024-08-12T12:00:00Z',
    a_features: {
      jitter: { local: 0.01, rap: 0.005, ppq5: 0.006, ddp: 0.004 },
      shimmer: { local: 0.02, apq3: 0.01, apq5: 0.015, apq11: 0.017, dda: 0.008 },
      hnr: 12,
      nhr: 0.02,
      f0: 180,
      max_f0: 200,
      min_f0: 150,
    },
    sentence_features: {
      cpp: 5.6,
      csid: 3.2,
      sampling_data: {
        sampling_rate: 44100,
        data_points: [{ energy: 0.5, frequency: 110 }],
      },
    },
  },
]

export default function DoctorGraphMolecule() {
  const allData: VoiceAnalysisData[] = dummyData

  // 🔸 날짜 내림차순
  const sorted = useMemo(() => {
    return [...allData].sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
  }, [allData]);

  const [selectedDates, setSelectedDates] = useState<string[]>([sorted[0].created_at]); // 최신 날짜

  // 🔸 선택된 날짜 기준으로 7개 추출
  const filteredData = useMemo(() => {
    const startIndex = sorted.findIndex((d) => d.created_at === selectedDates[0]);
    const sliced = sorted.slice(startIndex, startIndex + 7);
    return [...sliced].sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime());
  }, [selectedDates, sorted]);

  // 🔸 현재 보여줄 지표 (향후 상태로 분리 가능)
  const selectedFeatures = ['jitter.local', 'nhr'];

  return (
    <div
      style={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: '#f9fafb',
        padding: '24px',
        boxSizing: 'border-box',
      }}
    >
      <Container>
        <Text>분석된 음성 데이터 날짜</Text>
        <DateSelector
          availableDates={sorted.map((d) => d.created_at)}
          selectedDates={selectedDates}
          onChange={setSelectedDates}
        />

        <div style={{ width: '100%', maxWidth: '400px', height: '300px' }}>
          <DoctorDetailGraph data={filteredData} featureKeys={selectedFeatures} />
        </div>

      </Container>
    </div>
  );
}
