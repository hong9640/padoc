"use client";

import React, { useState } from "react";
import AudioWaveformController from "@/components/molecules/audioWaveformController";
import { format } from "date-fns";

interface VoiceData {
  voice_id: number;
  patient_id: number;
  file_path: string;
  created_at: string;
  a_features: {
    jitter: { local: number };
    shimmer: { local: number };
    hnr: number;
    nhr: number;
    f0: number;
    max_f0: number;
    min_f0: number;
  };
  sentence_features: {
    cpp: number;
    csid: number;
  };
}

interface PatientVoiceTrainingTableProps {
  data: VoiceData[];
}

const PatientVoiceTrainingTable: React.FC<PatientVoiceTrainingTableProps> = ({ data }) => {
  const [selectedAudio, setSelectedAudio] = useState<string | null>(null);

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

  // 지표 목록 정의
  const metrics: {
    label: string;
    getValue: (voice: VoiceData | null) => React.ReactNode;
  }[] = [
    { label: "Jitter", getValue: (v) => v?.a_features.jitter.local ?? "-" },
    { label: "Shimmer", getValue: (v) => v?.a_features.shimmer.local ?? "-" },
    { label: "HNR", getValue: (v) => v?.a_features.hnr ?? "-" },
    { label: "NHR", getValue: (v) => v?.a_features.nhr ?? "-" },
    { label: "F0", getValue: (v) => v?.a_features.f0 ?? "-" },
    { label: "Max F0", getValue: (v) => v?.a_features.max_f0 ?? "-" },
    { label: "Min F0", getValue: (v) => v?.a_features.min_f0 ?? "-" },
    { label: "CPP", getValue: (v) => v?.sentence_features.cpp ?? "-" },
    { label: "CSID", getValue: (v) => v?.sentence_features.csid ?? "-" },
    {
      label: "재생",
      getValue: (v) =>
        v ? (
          <button onClick={() => setSelectedAudio(v.file_path)}>▶️</button>
        ) : (
          "-"
        ),
    },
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

      {selectedAudio && (
        <div style={{ marginTop: "2rem" }}>
          <h4>재생 중인 파일: {selectedAudio}</h4>
          <AudioWaveformController src={selectedAudio} />
        </div>
      )}
    </div>
  );
};

const thStyle: React.CSSProperties = {
  border: "1px solid #ccc",
  padding: "8px",
  backgroundColor: "#113172",
  textAlign: "center",
};

const tdStyle: React.CSSProperties = {
  border: "1px solid #ccc",
  padding: "8px",
  textAlign: "center",
};

export default PatientVoiceTrainingTable;
