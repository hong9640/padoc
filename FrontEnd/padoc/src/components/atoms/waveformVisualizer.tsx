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

    // 캔버스 해상도 개선 (디바이스 픽셀 비율 고려)
    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    
    // 컨텍스트 스케일 조정
    ctx.scale(dpr, dpr);
    
    // 안티앨리어싱 활성화
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';

    const width = rect.width;
    const height = rect.height;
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
      
      // 선 두께를 캔버스 크기에 비례하여 동적으로 조정
      const lineWidth = Math.max(0.5, Math.min(1.5, width / 300));
      ctx.lineWidth = lineWidth;
      ctx.strokeStyle = colors.primary; // 메인 브랜드 컬러 (--primary)

      const totalDuration = 5000; // 5초 (밀리초)
      const sampleRate = 60; // 초당 60개 샘플 (원래대로 복원)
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
      style={{ 
        border: `1px solid ${colors.border}`, 
        borderRadius: '8px', 
        marginLeft: '10px', 
        width: '100%', 
        height: '100px',
        display: 'block' // 인라인 요소로 인한 여백 제거
      }}
    />
  );
}

