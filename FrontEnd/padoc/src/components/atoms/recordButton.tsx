'use client';
import { useState } from 'react';

export default function RecordButton() {
  const [isRecording, setIsRecording] = useState(false);

  const handleClick = () => {
    setIsRecording(prev => !prev);
    // 🔊 실제 녹음 시작/중지 기능은 나중에 연결
    console.log(isRecording ? '🔇 녹음 종료' : '🎙️ 녹음 시작');
  };

  return (
    <button
      onClick={handleClick}
      style={{
        width: '140px',
        height: '140px',
        backgroundColor: isRecording ? '#d93025' : '#113172',
        color: 'white',
        fontSize: '1rem',
        borderRadius: '100%',
        border: 'solid white 2px',
        cursor: 'pointer',
        transition: 'all 0.2s'
      }}
    >
      {isRecording ? '🔴 Recording' : '🎙️ Click to Record'}
    </button>
  );
}
