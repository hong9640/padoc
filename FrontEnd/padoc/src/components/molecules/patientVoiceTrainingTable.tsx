"use client";

import React from "react";
import AudioWaveformController from "@/components/molecules/audioWaveformController";
import { format } from "date-fns";
import { useRouter } from "next/navigation";

interface VoiceData {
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
  };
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
  };
  created_at: string;
}

interface PatientVoiceTrainingTableProps {
  data: VoiceData[];
}

const PatientVoiceTrainingTable: React.FC<PatientVoiceTrainingTableProps> = ({ data }) => {
  const router = useRouter();

  // 날짜 리스트 추출
  const uniqueDates = Array.from(
    new Set(data.map((d) => format(new Date(d.created_at), "yyyy-MM-dd")))
  );

  // 날짜별 voiceData 매핑
  const voiceMap: Record<string, VoiceData | null> = {};
  uniqueDates.forEach((date) => {
    const voice = data.find(
      (d) => format(new Date(d.created_at), "yyyy-MM-dd") === date
    );
    voiceMap[date] = voice ?? null;
  });

  // 지표 목록 정의 (재생 버튼을 맨 위로 이동)
  const metrics: {
    label: string;
    getValue: (voice: VoiceData | null) => React.ReactNode;
  }[] = [
    {
      label: "재생",
      getValue: (v) =>
        v ? (
          <button onClick={() => router.push(`/play/${v.voice_id}`)} style= {{ cursor: 'pointer' }}>▶️</button>
        ) : (
          "-"
        ),
    },
    { label: "Jitter", getValue: (v) => v?.ah_features.jitter.local ?? "-" },
    { label: "Shimmer", getValue: (v) => v?.ah_features.shimmer.local ?? "-" },
    { label: "HNR", getValue: (v) => v?.ah_features.hnr ?? "-" },
    { label: "NHR", getValue: (v) => v?.ah_features.nhr ?? "-" },
    { label: "F0", getValue: (v) => v?.ah_features.f0 ?? "-" },
    { label: "Max F0", getValue: (v) => v?.ah_features.max_f0 ?? "-" },
    { label: "Min F0", getValue: (v) => v?.ah_features.min_f0 ?? "-" },
    { label: "CPP", getValue: (v) => v?.sentence_features.cpp ?? "-" },
    { label: "CSID", getValue: (v) => v?.sentence_features.csid ?? "-" },
  ];

  return (
    <div>
      <table style={{ width: "100%", borderCollapse: "collapse", marginBottom: "2rem" }}>
        <thead>
          <tr>
            <th style={thStyle}>지표 / 날짜</th>
            {uniqueDates.map((date) => (
              <th key={date} style={thStyle}>
                {date}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {metrics.map((metric) => (
            <tr key={metric.label}>
              <td style={tdStyle}>{metric.label}</td>
              {uniqueDates.map((date) => (
                <td key={date} style={tdStyle}>
                  {metric.getValue(voiceMap[date])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

const thStyle: React.CSSProperties = {
  border: "1px solid #ccc",
  padding: "8px",
  backgroundColor: "#113172",
  textAlign: "center",
  color: "black",
};

const tdStyle: React.CSSProperties = {
  border: "1px solid #ccc",
  padding: "8px",
  textAlign: "center",
};

export default PatientVoiceTrainingTable;
