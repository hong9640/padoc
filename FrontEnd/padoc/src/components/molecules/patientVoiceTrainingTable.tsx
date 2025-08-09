"use client";

import React, { useState, useEffect, useMemo } from "react";
import { format, parseISO } from "date-fns";
import { useRouter } from "next/navigation";

import { VoiceData } from "@/store/patientTrainingInformationStore";

interface PatientVoiceTrainingTableProps {
  data: VoiceData[];
}

const PatientVoiceTrainingTable: React.FC<PatientVoiceTrainingTableProps> = ({ data }) => {
  const router = useRouter();
  const pageSize = 7;

  const allAhData = useMemo(() => data
    .filter(d => d.recording_type === 'voice_ah')
    .sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime()), [data]);

  const totalItems = allAhData.length;
  const totalPages = Math.ceil(totalItems / pageSize);
  const [currentPage, setCurrentPage] = useState(totalPages > 0 ? totalPages - 1 : 0);

  useEffect(() => {
    const newTotalPages = Math.ceil(allAhData.length / pageSize);
    setCurrentPage(newTotalPages > 0 ? newTotalPages - 1 : 0);
  }, [allAhData.length, pageSize]);

  const ahData = useMemo(() => {
    if (totalItems === 0) {
      return [];
    }
    let firstPageSize = totalItems % pageSize;
    if (firstPageSize === 0 && totalItems > 0) {
      firstPageSize = pageSize;
    }

    if (currentPage === 0) {
      return allAhData.slice(0, firstPageSize);
    } else {
      const startIndex = firstPageSize + (currentPage - 1) * pageSize;
      const endIndex = startIndex + pageSize;
      return allAhData.slice(startIndex, endIndex);
    }
  }, [allAhData, currentPage, pageSize, totalItems]);

  const uniqueDates = Array.from(
    new Set(ahData.map((d) => format(new Date(d.created_at), "yyyy-MM-dd")))
  ).sort((a, b) => new Date(a).getTime() - new Date(b).getTime());

  const voiceMap: Record<string, VoiceData[]> = {};
  ahData.forEach((voice) => {
    try {
      const date = format(parseISO(voice.created_at), "yyyy-MM-dd");
      if (!voiceMap[date]) {
        voiceMap[date] = [];
      }
      voiceMap[date].push(voice);
    } catch (error) {
      console.error('날짜 파싱 오류:', voice.created_at, error);
    }
  });

  Object.keys(voiceMap).forEach((date) => {
    voiceMap[date].sort((a, b) => {
      try {
        return parseISO(a.created_at).getTime() - parseISO(b.created_at).getTime();
      } catch (error) {
        console.error('정렬 중 날짜 파싱 오류:', error);
        return 0;
      }
    });
  });

  const metrics = [
    {
      label: "재생",
      getValue: (v: VoiceData | null) =>
        v ? (
          <button onClick={() => router.push(`/play/${v.voice_id}`)} style={{ cursor: 'pointer' }}>▶️</button>
        ) : (
          "-"
        ),
    },
    { label: "Jitter", getValue: (v: VoiceData | null) => v?.ah_features?.jitter.local ?? "-" },
    { label: "Shimmer", getValue: (v: VoiceData | null) => v?.ah_features?.shimmer.local ?? "-" },
    { label: "HNR", getValue: (v: VoiceData | null) => v?.ah_features?.hnr ?? "-" },
    { label: "NHR", getValue: (v: VoiceData | null) => v?.ah_features?.nhr ?? "-" },
    { label: "F0", getValue: (v: VoiceData | null) => v?.ah_features?.f0 ?? "-" },
    { label: "Max F0", getValue: (v: VoiceData | null) => v?.ah_features?.max_f0 ?? "-" },
    { label: "Min F0", getValue: (v: VoiceData | null) => v?.ah_features?.min_f0 ?? "-" },
  ];

  const handlePrevPage = () => {
    setCurrentPage(prev => Math.max(prev - 1, 0));
  };

  const handleNextPage = () => {
    setCurrentPage(prev => Math.min(prev + 1, totalPages - 1));
  };

  return (
    <div>
      {allAhData.length > 0 ? (
        <>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "8px", gap: "8px" }}>
            <button onClick={handlePrevPage} disabled={currentPage === 0} style={{ padding: "8px 16px", backgroundColor: currentPage === 0 ? "#ccc" : "#113172", color: "white", border: "none", borderRadius: "4px", cursor: currentPage === 0 ? "not-allowed" : "pointer", fontSize: "14px", fontWeight: "bold" }}>
              ← 이전
            </button>
            <div style={{ flex: 1, textAlign: "center", fontSize: "12px", color: "#666" }}>
              {currentPage + 1} / {totalPages} 페이지
            </div>
            <button onClick={handleNextPage} disabled={currentPage >= totalPages - 1} style={{ padding: "8px 16px", backgroundColor: currentPage >= totalPages - 1 ? "#ccc" : "#113172", color: "white", border: "none", borderRadius: "4px", cursor: currentPage >= totalPages - 1 ? "not-allowed" : "pointer", fontSize: "14px", fontWeight: "bold" }}>
              최신 →
            </button>
          </div>
          <div className="table-container" style={{ overflowX: "auto", border: "1px solid #ccc", borderRadius: "4px", marginBottom: "2rem" }}>
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr>
                  <th style={thStyle}>날짜</th>
                  {uniqueDates.map((date) => (
                    <th key={date} style={thStyle} colSpan={voiceMap[date]?.length || 1}>
                      {format(parseISO(date), 'MM/dd')}
                    </th>
                  ))}
                </tr>
                <tr>
                  <th style={thStyle}>시간</th>
                  {uniqueDates.map((date) => 
                    voiceMap[date]?.map((voice, index) => (
                      <th key={`${date}-${index}`} style={thStyle}>
                        {format(parseISO(voice.created_at), 'HH:mm')}
                      </th>
                    )) || <th style={thStyle}>-</th>
                  )}
                </tr>
              </thead>
              <tbody>
                {metrics.map((metric) => (
                  <tr key={metric.label}>
                    <td style={tdStyle}>{metric.label}</td>
                    {uniqueDates.map((date) => 
                      voiceMap[date]?.map((voice, index) => (
                        <td key={`${date}-${index}`} style={tdStyle}>
                          {metric.getValue(voice)}
                        </td>
                      )) || <td style={tdStyle}>-</td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : (
        <div className="text-center py-8 text-gray-500">
          /아/ 발성 훈련 데이터가 없습니다.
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
  color: "white",
  whiteSpace: "nowrap",
};

const tdStyle: React.CSSProperties = {
  border: "1px solid #ccc",
  padding: "8px",
  textAlign: "center",
};

export default PatientVoiceTrainingTable;