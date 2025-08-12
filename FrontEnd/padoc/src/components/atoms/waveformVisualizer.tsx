'use client';

import { useEffect, useRef } from 'react';
import { getThemeColors } from '@/utils/theme';

interface WaveformVisualizerProps {
  isRecording: boolean;
  decibelHistory: number[];
}

export default function WaveformVisualizer({ isRecording, decibelHistory }: WaveformVisualizerProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const startTimeRef = useRef<number | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    const colors = getThemeColors();

    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = colors.grayBg; // 회색 배경 (--gray-bg)
    ctx.fillRect(0, 0, width, height);

    if (isRecording || decibelHistory.length > 0) {
      // 녹음 시작 시간 설정
      if (isRecording && startTimeRef.current === null) {
        startTimeRef.current = Date.now();
      }

      ctx.beginPath();
      ctx.lineWidth = 2;
      ctx.strokeStyle = colors.primary; // 메인 브랜드 컬러 (--primary)

      const totalDuration = 5000; // 5초 (밀리초)
      const sampleRate = 60; // 초당 60개 샘플
      const timePerSample = 1000 / sampleRate; // 각 샘플 간의 시간 간격 (밀리초)
      
      // 현재 시간 기준으로 파형 위치 계산
      const currentTime = Date.now();
      const elapsedTime = startTimeRef.current ? currentTime - startTimeRef.current : 0;
      
      // 5초 윈도우 내의 데이터만 표시
      const windowStartTime = Math.max(0, elapsedTime - totalDuration);
      const windowEndTime = elapsedTime;
      
      for (let i = 0; i < decibelHistory.length; i++) {
        const decibel = decibelHistory[i];
        const sampleTime = i * timePerSample;
        
        // 현재 샘플이 5초 윈도우 내에 있는지 확인
        if (sampleTime >= windowStartTime && sampleTime <= windowEndTime) {
          // y 값 계산: 데시벨(-100 ~ 0)을 캔버스 높이(0 ~ height)로 매핑
          const y = (1 - (decibel + 100) / 100) * height;
          
          // x 위치 계산: 5초 윈도우 내에서의 상대적 위치
          const relativeTime = sampleTime - windowStartTime;
          const x = (relativeTime / totalDuration) * width;
          
          if (i === 0 || relativeTime === 0) {
            ctx.moveTo(x, y);
          } else {
            ctx.lineTo(x, y);
          }
        }
      }
      ctx.stroke();
    }

    // 녹음이 끝나면 시작 시간 초기화
    if (!isRecording) {
      startTimeRef.current = null;
    }

  }, [isRecording, decibelHistory]);

  const colors = getThemeColors();
  
  return (
    <canvas
      ref={canvasRef}
      width={400}
      height={100}
      style={{ border: `1px solid ${colors.border}`, borderRadius: '8px', marginLeft: '10px' }}
    />
  );
}

