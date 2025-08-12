"use client";

import {
  Chart as ChartJS,
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend,
} from 'chart.js';
import { Radar } from 'react-chartjs-2';
import React, { use } from 'react';
import { format, parseISO } from 'date-fns';
import { useTestStore } from '@/store/testStore';
import { VoiceData } from '@/store/patientTrainingInformationStore';
import { getThemeColors } from '@/utils/theme';

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend);


interface RadarChartProps {
  data1: VoiceData;
  data2?: VoiceData;
  backgroundColor?: string;
  width?: string;
  height?: string;
  showLegend?: boolean;
  showLabels?: boolean;
  showNormalRangeInfo?: boolean;
}

export default function RadarChart({ 
  data1, 
  data2, 
  backgroundColor = 'var(--card)',
  width = '100%',
  height = 'auto',
  showLegend = true,
  showLabels = true,
  showNormalRangeInfo = false
}: RadarChartProps) {
  const labels = ['Jitter', 'Shimmer', 'NHR', 'F0', 'Max F0', 'Min F0'];
  const colors = getThemeColors();

  // ✅ 정상 범위 값
  const normalRange = useTestStore((state) => state.normalRange);

  // ✅ 정규화: 정상값을 0.5로 만들고 ±range에 따라 0~1로 조정
  const normalizeWithCenter = (value: number, center: number, range: number) =>
    Math.max(0, Math.min(1, 0.5 + (value - center) / (2 * range)));

  const normalizeVoiceData = (data: VoiceData) => [
    normalizeWithCenter(data.ah_features?.jitter.local ?? 0, normalRange.jitter.local, 0.005),
    normalizeWithCenter(data.ah_features?.shimmer.local ?? 0, normalRange.shimmer.local, 0.05),
    normalizeWithCenter(data.ah_features?.nhr ?? 0, normalRange.nhr, 0.01),
    normalizeWithCenter(data.ah_features?.f0 ?? 0, normalRange.f0, 100),
    normalizeWithCenter(data.ah_features?.max_f0 ?? 0, normalRange.max_f0, 100),
    normalizeWithCenter(data.ah_features?.min_f0 ?? 0, normalRange.min_f0, 70),
  ];

  const originalValues1 = [
    data1.ah_features?.jitter.local,
    data1.ah_features?.shimmer.local,
    data1.ah_features?.nhr,
    data1.ah_features?.f0,
    data1.ah_features?.max_f0,
    data1.ah_features?.min_f0,
  ];

  const originalValues2 = data2
    ? [
      data2.ah_features?.jitter.local,
      data2.ah_features?.shimmer.local,
      data2.ah_features?.nhr,
      data2.ah_features?.f0,
      data2.ah_features?.max_f0,
      data2.ah_features?.min_f0,
    ]
    : [];

  const datasets = [];

  // ✅ 정상 범위는 data2 없을 때만 표시
  if (!data2) {
    datasets.push({
      label: '정상 범위',
      data: normalizeVoiceData({
        ah_features: normalRange,
      } as VoiceData),
      backgroundColor: `${colors.success}4D`, // 연두색 (--success) with 30% opacity
      borderColor: colors.success, // 연두색 (--success)
      borderWidth: 0,
      pointBackgroundColor: colors.success,
      pointBorderColor: colors.success,
    });
  }

  const data1Label = (() => {
    try {
      return data1.created_at ? format(parseISO(data1.created_at), 'MM/dd HH:mm') : '테스트 결과';
    } catch (error) {
      return '테스트 결과';
    }
  })();

  // ✅ 첫 번째 측정값
  datasets.push({
    label: data1Label,
    data: normalizeVoiceData(data1),
    backgroundColor: `${colors.accent}4D`, // 파랑 (--accent) with 30% opacity
    borderColor: colors.accent, // 파랑 (--accent)
    borderWidth: 3,
    pointBackgroundColor: colors.accent,
    pointBorderColor: colors.accent,
  });

  // ✅ 두 번째 측정값 (비교)
  if (data2) {
    const data2Label = (() => {
      try {
        return data2.created_at ? format(parseISO(data2.created_at), 'MM/dd HH:mm') : '비교 데이터';
      } catch (error) {
        return '비교 데이터';
      }
    })();
    
    datasets.unshift({
      label: data2Label,
      data: normalizeVoiceData(data2),
      backgroundColor: `${colors.warning}4D`, // 빨강 (--warning) with 30% opacity
      borderColor: colors.warning, // 빨강 (--warning)
      borderWidth: 3,
      pointBackgroundColor: colors.warning,
      pointBorderColor: colors.warning,
    });
  }


  const chartData = {
    labels,
    datasets,
  };

  const options = {
    scales: {
      r: {
        beginAtZero: true,
        suggestedMin: 0,
        suggestedMax: 1,
        ticks: {
          display: false,
        },
        pointLabels: {
          display: showLabels,
          font: {
            size: 14,
            color: 'var(--text)', // 테마에 맞는 텍스트 색상 사용
          },
        },
        grid: {
          color: 'var(--border)', // 테마에 맞는 경계선 색상 사용
        },
        backgroundColor: backgroundColor, // 배경색 설정
      },
    },
    plugins: {
      legend: {
        display: showLegend,
        position: 'right' as const,
        labels: {
          usePointStyle: true,
          pointStyle: 'circle',
          color: 'var(--text)', // 테마에 맞는 텍스트 색상 사용
        },
      },
      tooltip: {
        backgroundColor: 'var(--card)',
        titleColor: 'var(--text)',
        bodyColor: 'var(--text)',
        borderColor: 'var(--border)',
        borderWidth: 1,
        callbacks: {
          label: function (context: any) {
            const index = context.dataIndex;
            const datasetIndex = context.datasetIndex;
            const label = context.dataset.label || '';

            let value;

            const normalValues = [
              normalRange.jitter.local,
              normalRange.shimmer.local,
              normalRange.nhr,
              normalRange.f0,
              normalRange.max_f0,
              normalRange.min_f0,
            ];

            if (data2) {
              if (label === '정상 범위') {
                value = normalValues[index];
              } else if (datasetIndex === 0) {
                value = originalValues2[index];
              } else if (datasetIndex === 1) {
                value = originalValues1[index];
              }
            } else {
              if (label === '정상 범위') {
                value = normalValues[index];
              } else if (datasetIndex === 1) {
                value = originalValues1[index];
              }
            }

            return `${label}: ${value}`;
          },
        },
      },
    },
    responsive: true,
    maintainAspectRatio: false,
  };

  return (
    <div style={{ 
      width: width, 
      height: height,
      backgroundColor: backgroundColor,
      borderRadius: '8px',
      padding: '16px'
    }}>
      <Radar data={chartData} options={options} />
      {showNormalRangeInfo && (
        <div style={{
          marginTop: '12px',
          padding: '8px 12px',
          backgroundColor: 'var(--banner-success-bg)',
          border: '1px solid var(--banner-success-border)',
          borderRadius: '6px',
          fontSize: '0.9rem',
          color: 'var(--banner-success-text)',
          textAlign: 'center'
        }}>
          초록색 영역: 정상 범위
        </div>
      )}
    </div>
  );
}