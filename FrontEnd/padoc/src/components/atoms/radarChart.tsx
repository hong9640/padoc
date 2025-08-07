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
import { useTestStore } from '@/store/testStore';

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend);

interface VoiceData {
  date?: string;
  jitter_local: number;
  shimmer_local: number;
  nhr: number;
  f0: number;
  max_f0: number;
  min_f0: number;
}

interface RadarChartProps {
  data1: VoiceData;
  data2?: VoiceData;
}

export default function RadarChart({ data1, data2 }: RadarChartProps) {
  const labels = ['Jitter', 'Shimmer', 'NHR', 'F0', 'Max F0', 'Min F0'];

  // ✅ 정상 범위 값
  const normalRange = useTestStore((state) => state.normalRange);

  // ✅ 정규화: 정상값을 0.5로 만들고 ±range에 따라 0~1로 조정
  const normalizeWithCenter = (value: number, center: number, range: number) =>
    Math.max(0, Math.min(1, 0.5 + (value - center) / (2 * range)));

  const normalizeVoiceData = (data: VoiceData) => [
    normalizeWithCenter(data.jitter_local, normalRange.jitter_local, 0.005),
    normalizeWithCenter(data.shimmer_local, normalRange.shimmer_local, 0.05),
    normalizeWithCenter(data.nhr, normalRange.nhr, 0.01),
    normalizeWithCenter(data.f0, normalRange.f0, 100),
    normalizeWithCenter(data.max_f0, normalRange.max_f0, 100),
    normalizeWithCenter(data.min_f0, normalRange.min_f0, 70),
  ];

  const originalValues1 = [
    data1.jitter_local,
    data1.shimmer_local,
    data1.nhr,
    data1.f0,
    data1.max_f0,
    data1.min_f0,
  ];

  const originalValues2 = data2
    ? [
      data2.jitter_local,
      data2.shimmer_local,
      data2.nhr,
      data2.f0,
      data2.max_f0,
      data2.min_f0,
    ]
    : [];

  const datasets = [];

  // ✅ 정상 범위는 data2 없을 때만 표시
  if (!data2) {
    datasets.push({
      label: '정상 범위',
      data: normalizeVoiceData({
        date: '',
        ...normalRange,
      }),
      backgroundColor: 'rgba(144, 238, 144, 0.6)', // 연두색
      borderColor: 'rgba(144, 238, 144, 1)',
      borderWidth: 0,
    });
  }

  // ✅ 첫 번째 측정값
  datasets.push({
    label: data1.date,
    data: normalizeVoiceData(data1),
    backgroundColor: 'rgba(100, 149, 237, 0.3)', // 파랑
    borderColor: 'rgba(100, 149, 237, 1)',
    borderWidth: 3,
  });

  // ✅ 두 번째 측정값 (비교)
  if (data2) {
    datasets.unshift({
      label: data2.date,
      data: normalizeVoiceData(data2),
      backgroundColor: 'rgba(255, 99, 132, 0.3)', // 빨강
      borderColor: 'rgba(255, 99, 132, 1)',
      borderWidth: 3,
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
          font: {
            size: 14,
          },
        },
        grid: {
          color: '#eee',
        },
      },
    },
    plugins: {
      legend: {
        position: 'right' as const,
        labels: {
          usePointStyle: true,
          pointStyle: 'circle',
        },
      },
      tooltip: {
        callbacks: {
          label: function (context: any) {
            const index = context.dataIndex;
            const datasetIndex = context.datasetIndex;
            const label = context.dataset.label || '';

            let value;

            const normalValues = [
              normalRange.jitter_local,
              normalRange.shimmer_local,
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
  };

  return (
    <div className="w-full max-w-md mx-auto">
      <Radar data={chartData} options={options} />
    </div>
  );
}
