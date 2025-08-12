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
import { getChartColors, getDoctorColors } from '@/utils/theme';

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
  const chartColors = getChartColors();
  const doctorColors = getDoctorColors();
  
  if (!data) {
    return (
      <div className="text-center py-8" style={{ color: doctorColors.textLight, fontSize: '1.1rem', fontStyle: 'italic' }}>
        차트를 보려면 테이블에서 데이터 행을 선택하세요.
      </div>
    );
  }

  if (!data.sentence_features?.sampling_data?.data_points) {
    return (
      <div className="text-center py-8" style={{ color: doctorColors.textLight, fontSize: '1.1rem', fontStyle: 'italic' }}>
        sampling_data가 없습니다.
      </div>
    );
  }

  const dataPoints = data.sentence_features.sampling_data.data_points;

  if (!Array.isArray(dataPoints)) {
    return (
      <div className="text-center py-8" style={{ color: doctorColors.textLight, fontSize: '1.1rem', fontStyle: 'italic' }}>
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
        borderColor: chartColors.primary, // 차트 메인 색상
        backgroundColor: `${chartColors.primary}80`, // 차트 메인 색상 with 50% opacity
        yAxisID: 'y',
        borderWidth: 2,
        pointRadius: 4,
        pointHoverRadius: 6,
      },
      {
        label: 'Frequency',
        data: dataPoints.map(point => point.frequency),
        borderColor: chartColors.secondary, // 차트 보조 색상
        backgroundColor: `${chartColors.secondary}80`, // 차트 보조 색상 with 50% opacity
        yAxisID: 'y1',
        borderWidth: 2,
        pointRadius: 4,
        pointHoverRadius: 6,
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
        text: 'Energy & Frequency 그래프',
        color: doctorColors.primary,
        font: {
          size: 16,
          weight: 'bold' as const
        }
      },
      legend: {
        position: 'top' as const,
        labels: {
          color: doctorColors.text,
          font: {
            size: 12
          }
        }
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
          text: 'Energy',
          color: doctorColors.text,
          font: {
            size: 12,
            weight: 'bold' as const
          }
        },
        ticks: {
          color: doctorColors.text
        },
        grid: {
          color: chartColors.grid
        }
      },
      y1: {
        type: 'linear' as const,
        display: true,
        position: 'right' as const,
        title: {
          display: true,
          text: 'Frequency',
          color: doctorColors.text,
          font: {
            size: 12,
            weight: 'bold' as const
          }
        },
        ticks: {
          color: doctorColors.text
        },
        grid: {
          drawOnChartArea: false,
          color: chartColors.grid
        },
      },
    },
  };

  return (
    <div className="w-full max-w-4xl mx-auto mt-8" style={{ padding: '1rem', backgroundColor: doctorColors.card, borderRadius: '12px', border: `1px solid ${doctorColors.border}` }}>
      <Line data={chartData} options={options} />
    </div>
  );
}
