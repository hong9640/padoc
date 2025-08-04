'use client';

import { useEffect, useRef } from 'react';

interface WaveformVisualizerProps {
  isRecording: boolean;
  decibelHistory: number[];
}

export default function WaveformVisualizer({ isRecording, decibelHistory }: WaveformVisualizerProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;

    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = '#f0f0f0';
    ctx.fillRect(0, 0, width, height);

    if (isRecording || decibelHistory.length > 0) {
      ctx.beginPath();
      ctx.lineWidth = 2;
      ctx.strokeStyle = '#113172';

      const sliceWidth = width / (decibelHistory.length - 1);
      
      for (let i = 0; i < decibelHistory.length; i++) {
        const decibel = decibelHistory[i];
        // y 값 계산: 데시벨(-100 ~ 0)을 캔버스 높이(0 ~ height)로 매핑
        const y = (1 - (decibel + 100) / 100) * height;
        const x = i * sliceWidth;

        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      }
      ctx.stroke();
    }

  }, [isRecording, decibelHistory]);

  return (
    <canvas
      ref={canvasRef}
      width={400}
      height={100}
      style={{ border: '1px solid #ccc', borderRadius: '8px', marginLeft: '10px' }}
    />
  );
}

