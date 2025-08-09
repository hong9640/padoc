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

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

interface MetricTrendChartProps {
  metricLabel: string;
  chartLabels: string[];
  chartValues: (number | null | undefined)[];
}

export default function MetricTrendChart({ metricLabel, chartLabels, chartValues }: MetricTrendChartProps) {
  const data = {
    labels: chartLabels,
    datasets: [
      {
        label: metricLabel,
        data: chartValues.map(v => (v === null || v === undefined ? NaN : v)), // Handle null/undefined for gaps
        borderColor: 'rgb(255, 99, 132)',
        backgroundColor: 'rgba(255, 99, 132, 0.5)',
        tension: 0.1,
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        display: true,
      },
      title: {
        display: true,
        text: `${metricLabel} 추세`,
      },
    },
    scales: {
      y: {
        beginAtZero: false,
      },
    },
  };

  return <Line options={options} data={data} />;
}
