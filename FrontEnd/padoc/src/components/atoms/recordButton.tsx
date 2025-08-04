'use client';

interface RecordButtonProps {
  isRecording: boolean;
  onClick: () => void;
}

export default function RecordButton({ isRecording, onClick }: RecordButtonProps) {
  return (
    <button
      onClick={onClick}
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
