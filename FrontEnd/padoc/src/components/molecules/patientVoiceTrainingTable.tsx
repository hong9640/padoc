"use client";

import React from "react";
import AudioWaveformController from "@/components/molecules/audioWaveformController";
import { format, parseISO } from "date-fns";
import { useRouter } from "next/navigation";

import { VoiceData } from "@/store/patientTrainingInformationStore";

interface PatientVoiceTrainingTableProps {
  data: VoiceData[];
}

const PatientVoiceTrainingTable: React.FC<PatientVoiceTrainingTableProps> = ({ data }) => {
  const router = useRouter();
  const [scrollPosition, setScrollPosition] = React.useState(0);
  const scrollContainerRef = React.useRef<HTMLDivElement>(null);

  // 최근 7개 데이터만 필터링
  const recentData = data
    .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
    .slice(0, 7);

  // 날짜 리스트 추출 (필터링된 recentData 기준) 및 정렬
  const uniqueDates = Array.from(
    new Set(recentData.map((d) => format(new Date(d.created_at), "yyyy-MM-dd")))
  ).sort((a, b) => new Date(a).getTime() - new Date(b).getTime());

  // 날짜별로 그룹화된 voiceData 매핑 (최근 7개만)
  const voiceMap: Record<string, VoiceData[]> = {};
  recentData.forEach((voice) => {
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

  // 각 날짜별로 시간순으로 정렬 (최신이 오른쪽에 오도록)
  Object.keys(voiceMap).forEach((date) => {
    voiceMap[date].sort((a, b) => {
      try {
        return parseISO(a.created_at).getTime() - parseISO(b.created_at).getTime(); // 오름차순으로 변경
      } catch (error) {
        console.error('정렬 중 날짜 파싱 오류:', error);
        return 0;
      }
    });
  });

  // recording_type에 따른 지표 목록 정의
  const getMetrics = (recordingType: string) => {
    const baseMetrics = [
      {
        label: "재생",
        getValue: (v: VoiceData | null) =>
          v ? (
            <button onClick={() => router.push(`/play/${v.voice_id}`)} style={{ cursor: 'pointer' }}>▶️</button>
          ) : (
            "-"
          ),
      },
    ];

    if (recordingType === 'voice_ah') {
      return [
        ...baseMetrics,
        { label: "Jitter", getValue: (v: VoiceData | null) => v?.ah_features?.jitter.local ?? "-" },
        { label: "Shimmer", getValue: (v: VoiceData | null) => v?.ah_features?.shimmer.local ?? "-" },
        { label: "HNR", getValue: (v: VoiceData | null) => v?.ah_features?.hnr ?? "-" },
        { label: "NHR", getValue: (v: VoiceData | null) => v?.ah_features?.nhr ?? "-" },
        { label: "F0", getValue: (v: VoiceData | null) => v?.ah_features?.f0 ?? "-" },
        { label: "Max F0", getValue: (v: VoiceData | null) => v?.ah_features?.max_f0 ?? "-" },
        { label: "Min F0", getValue: (v: VoiceData | null) => v?.ah_features?.min_f0 ?? "-" },
      ];
    } else if (recordingType === 'voice_sentence') {
      return [
        ...baseMetrics,
        { label: "CPP", getValue: (v: VoiceData | null) => v?.sentence_features?.cpp ?? "-" },
        { label: "CSID", getValue: (v: VoiceData | null) => v?.sentence_features?.csid ?? "-" },
        { label: "Sampling Rate", getValue: (v: VoiceData | null) => v?.sentence_features?.sampling_data?.sampling_rate ?? "-" },
        { label: "Data Points", getValue: (v: VoiceData | null) => {
          const points = v?.sentence_features?.sampling_data?.data_points;
          return Array.isArray(points) ? points.length : "-";
        }},
      ];
    } else {
      return baseMetrics;
    }
  };

  // 첫 번째 데이터의 recording_type을 기준으로 지표 결정
  const firstData = recentData[0];
  const metrics = firstData ? getMetrics(firstData.recording_type) : [];

  // 스크롤 핸들러
  const handleScroll = (direction: "next" | "prev") => {
    if (scrollContainerRef.current) {
      const container = scrollContainerRef.current;
      const scrollAmount = 300; // 한 번에 스크롤할 픽셀 수

      if (direction === 'next') {
        container.scrollLeft += scrollAmount; // '다음' (최신) 쪽으로 스크롤
      } else {
        container.scrollLeft -= scrollAmount; // '이전' 쪽으로 스크롤
      }

      setScrollPosition(container.scrollLeft);
    }
  };

  // 스크롤 이벤트 리스너
  React.useEffect(() => {
    const container = scrollContainerRef.current;
    if (container) {
      const handleScrollEvent = () => {
        setScrollPosition(container.scrollLeft);
      };
      
      container.addEventListener('scroll', handleScrollEvent);
      return () => container.removeEventListener('scroll', handleScrollEvent);
    }
  }, []);

  // 키보드 단축키
  React.useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.target === document.body || event.target === document.documentElement) {
        if (event.key === 'ArrowLeft') {
          event.preventDefault();
          handleScroll('prev'); // 왼쪽 키 = 이전 데이터로
        } else if (event.key === 'ArrowRight') {
          event.preventDefault();
          handleScroll('next'); // 오른쪽 키 = 최신 데이터로
        }
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <div>
      {/* 테이블 컨테이너 */}
      {recentData.length > 0 ? (
        <>
          <style>{scrollbarStyles}</style>
          
          {/* 스크롤 컨트롤 버튼 */}
          <div style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "8px",
            gap: "8px"
          }}>
                         <button
               onClick={() => handleScroll('next')}
               style={{
                 padding: "8px 16px",
                 backgroundColor: "#113172",
                 color: "white",
                 border: "none",
                 borderRadius: "4px",
                 cursor: "pointer",
                 fontSize: "14px",
                 fontWeight: "bold"
               }}
             >
               최신 →
             </button>
            
                                       <div style={{
                flex: 1,
                textAlign: "center",
                fontSize: "12px",
                color: "#666"
              }}>
                왼쪽 버튼: 최신 데이터로, 오른쪽 버튼: 이전 데이터로 이동
              </div>
            
                         <button
               onClick={() => handleScroll('prev')}
               disabled={scrollPosition <= 0}
               style={{
                 padding: "8px 16px",
                 backgroundColor: scrollPosition <= 0 ? "#ccc" : "#113172",
                 color: "white",
                 border: "none",
                 borderRadius: "4px",
                 cursor: scrollPosition <= 0 ? "not-allowed" : "pointer",
                 fontSize: "14px",
                 fontWeight: "bold"
               }}
             >
               ← 이전
             </button>
          </div>
          
          <div 
            ref={scrollContainerRef}
            className="table-scroll-container"
            style={{ 
              overflowX: "auto", 
              border: "1px solid #ccc", 
              borderRadius: "4px",
              marginBottom: "2rem",
              scrollbarWidth: "thin",
              scrollbarColor: "#113172 #f0f0f0"
            }}
          >
                     {/* 스크롤 힌트 */}
           <div style={{
             padding: "8px",
             backgroundColor: "#f8f9fa",
             borderBottom: "1px solid #dee2e6",
             fontSize: "12px",
             color: "#6c757d",
             textAlign: "center"
           }}>
             💡 최근 7개 데이터만 표시됩니다. 위의 좌우 버튼이나 마우스 휠로 테이블을 이동할 수 있습니다. 최신 데이터는 오른쪽에 표시됩니다.
           </div>
          <table style={{ 
            width: "max-content", 
            minWidth: "100%", 
            borderCollapse: "collapse" 
          }}>
           <thead>
             <tr>
               <th style={thStyle}>지표 / 날짜</th>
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
                     return (
                       <th key={`${date}-${index}`} style={thStyle}>
                         -
                       </th>
                     );
                   }
                 }) || <th style={thStyle}>-</th>
               )}
             </tr>
             <tr>
               <th style={thStyle}>타입</th>
               {uniqueDates.map((date) => 
                 voiceMap[date]?.map((voice, index) => (
                   <th key={`${date}-${index}`} style={thStyle}>
                     {voice.recording_type}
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
          데이터가 없습니다.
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

// 스크롤바 스타일링을 위한 CSS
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