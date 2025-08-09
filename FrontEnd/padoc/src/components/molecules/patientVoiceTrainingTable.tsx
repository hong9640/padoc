"use client";

import React from "react";
import { format, parseISO } from "date-fns";
import { useRouter } from "next/navigation";

import { VoiceData } from "@/store/patientTrainingInformationStore";

interface PatientVoiceTrainingTableProps {
  data: VoiceData[];
}

const PatientVoiceTrainingTable: React.FC<PatientVoiceTrainingTableProps> = ({ data }) => {
  const router = useRouter();
  const [scrollPosition, setScrollPosition] = React.useState(0);
  const [maxScroll, setMaxScroll] = React.useState(0);
  const scrollContainerRef = React.useRef<HTMLDivElement>(null);

  // Filter for 'ah' data, sort, and take recent 7
  const ahData = data
    .filter(d => d.recording_type === 'voice_ah')
    .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
    .slice(0, 7);

  // Extract unique dates from the filtered data
  const uniqueDates = Array.from(
    new Set(ahData.map((d) => format(new Date(d.created_at), "yyyy-MM-dd")))
  ).sort((a, b) => new Date(a).getTime() - new Date(b).getTime());

  // Group data by date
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

  // Sort data within each date group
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

  // Define metrics for voice_ah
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

  const handleScroll = React.useCallback((direction: "next" | "prev") => {
    if (scrollContainerRef.current) {
      const container = scrollContainerRef.current;
      const scrollAmount = 300;
      if (direction === 'next') {
        container.scrollLeft += scrollAmount;
      } else {
        container.scrollLeft -= scrollAmount;
      }
    }
  }, []);

  React.useEffect(() => {
    const container = scrollContainerRef.current;
    if (container) {
      const updateScrollState = () => {
        const newMaxScroll = container.scrollWidth - container.clientWidth;
        setMaxScroll(newMaxScroll > 0 ? newMaxScroll : 0);
        setScrollPosition(container.scrollLeft);
      };
      setTimeout(() => {
        if (scrollContainerRef.current) {
          scrollContainerRef.current.scrollLeft = scrollContainerRef.current.scrollWidth - scrollContainerRef.current.clientWidth;
          updateScrollState();
        }
      }, 100);
      container.addEventListener('scroll', updateScrollState);
      window.addEventListener('resize', updateScrollState);
      return () => {
        container.removeEventListener('scroll', updateScrollState);
        window.removeEventListener('resize', updateScrollState);
      };
    }
  }, [ahData]);

  React.useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.target === document.body || event.target === document.documentElement) {
        if (event.key === 'ArrowLeft') {
          event.preventDefault();
          handleScroll('prev');
        } else if (event.key === 'ArrowRight') {
          event.preventDefault();
          handleScroll('next');
        }
      }
    };
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [handleScroll]);

  return (
    <div>
      {ahData.length > 0 ? (
        <>
          <style>{scrollbarStyles}</style>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "8px", gap: "8px" }}>
            <button onClick={() => handleScroll('prev')} disabled={scrollPosition <= 0} style={{ padding: "8px 16px", backgroundColor: scrollPosition <= 0 ? "#ccc" : "#113172", color: "white", border: "none", borderRadius: "4px", cursor: scrollPosition <= 0 ? "not-allowed" : "pointer", fontSize: "14px", fontWeight: "bold" }}>
              ← 이전
            </button>
            <div style={{ flex: 1, textAlign: "center", fontSize: "12px", color: "#666" }}>
              ← 이전 데이터로, 최신 데이터로 →
            </div>
            <button onClick={() => handleScroll('next')} disabled={scrollPosition >= maxScroll - 1} style={{ padding: "8px 16px", backgroundColor: scrollPosition >= maxScroll - 1 ? "#ccc" : "#113172", color: "white", border: "none", borderRadius: "4px", cursor: scrollPosition >= maxScroll - 1 ? "not-allowed" : "pointer", fontSize: "14px", fontWeight: "bold" }}>
              최신 →
            </button>
          </div>
          <div ref={scrollContainerRef} className="table-scroll-container" style={{ overflowX: "auto", border: "1px solid #ccc", borderRadius: "4px", marginBottom: "2rem", scrollbarWidth: "thin", scrollbarColor: "#113172 #f0f0f0" }}>
            <div style={{ padding: "8px", backgroundColor: "#f8f9fa", borderBottom: "1px solid #dee2e6", fontSize: "12px", color: "#6c757d", textAlign: "center" }}>
              💡 최근 7개 데이터만 표시됩니다. 위의 좌우 버튼이나 키보드 화살표로 테이블을 이동할 수 있습니다. 최신 데이터는 오른쪽에 표시됩니다.
            </div>
            <table style={{ width: "max-content", minWidth: "100%", borderCollapse: "collapse" }}>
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
                    voiceMap[date]?.map((voice, index) => {
                      try {
                        return (
                          <th key={`${date}-${index}`} style={thStyle}>
                            {format(parseISO(voice.created_at), 'HH:mm')}
                          </th>
                        );
                      } catch (error) {
                        console.error('시간 표시 오류:', voice.created_at, error);
                        return <th key={`${date}-${index}`} style={thStyle}>-</th>;
                      }
                    }) || <th style={thStyle}>-</th>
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

const scrollbarStyles = `
  .table-scroll-container::-webkit-scrollbar {
    height: 8px;
  }
  .table-scroll-container::-webkit-scrollbar-track {
    background: #f0f0f0;
    border-radius: 4px;
  }
  .table-scroll-container::-webkit-scrollbar-thumb {
    background: #113172;
    border-radius: 4px;
  }
  .table-scroll-container::-webkit-scrollbar-thumb:hover {
    background: #0a1f4a;
  }
`;

export default PatientVoiceTrainingTable;
