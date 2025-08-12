'use client';

import React from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { VoiceData } from '@/store/patientTrainingInformationStore';
import { getThemeColors } from '@/utils/theme';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

interface SentenceDataChartProps {
  data: VoiceData | null;
}

export default function SentenceDataChart({ data }: SentenceDataChartProps) {
  const colors = getThemeColors();
  
  if (!data) {
    return (
      <div className="text-center py-8 text-gray-500">
        차트를 보려면 테이블에서 데이터 행을 선택하세요.
      </div>
    );
  }

  if (!data.sentence_features?.sampling_data?.data_points) {
    return (
      <div className="text-center py-8 text-gray-500">
        sampling_data가 없습니다.
      </div>
    );
  }

  const dataPoints = data.sentence_features.sampling_data.data_points;

  if (!Array.isArray(dataPoints)) {
    return (
      <div className="text-center py-8 text-gray-500">
        data_points가 배열이 아닙니다.
      </div>
    );
  }

  const chartData = {
    labels: dataPoints.map((_, index) => `Point ${index + 1}`),
    datasets: [
      {
        label: 'Energy',
        data: dataPoints.map(point => point.energy || point.energe),
        borderColor: colors.accent, // 파랑색 (--accent)
        backgroundColor: `${colors.accent}80`, // 파랑색 with 50% opacity
        yAxisID: 'y',
      },
      {
        label: 'Frequency',
        data: dataPoints.map(point => point.frequency),
        borderColor: colors.warning, // 빨강색 (--warning)
        backgroundColor: `${colors.warning}80`, // 빨강색 with 50% opacity
        yAxisID: 'y1',
      }
    ]
  };

  const options = {
    responsive: true,
    interaction: {
      mode: 'index' as const,
      intersect: false,
    },
    stacked: false,
    plugins: {
      title: {
        display: true,
        text: 'Energy & Frequency Over Time'
      },
      legend: {
        position: 'top' as const,
      },
    },
    scales: {
      x: {
        ticks: {
          display: false,
        },
        grid: {
          display: false,
        }
      },
      y: {
        type: 'linear' as const,
        display: true,
        position: 'left' as const,
        title: {
          display: true,
          text: 'Energy'
        }
      },
      y1: {
        type: 'linear' as const,
        display: true,
        position: 'right' as const,
        title: {
          display: true,
          text: 'Frequency'
        },
        grid: {
          drawOnChartArea: false,
        },
      },
    },
  };

  return (
    <div className="w-full max-w-4xl mx-auto mt-8">
      <h3 className="text-lg font-semibold mb-4" style={{ color: colors.primary }}>Energy & Frequency 그래프</h3>
      <Line data={chartData} options={options} />
    </div>
  );
}
