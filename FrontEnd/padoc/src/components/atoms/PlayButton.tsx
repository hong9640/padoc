"use client"
import React, { useEffect, useRef, useState } from 'react';

// 컴포넌트에 전달될 props 정의
interface PlayButtonProps {
  size?: number; // 버튼의 크기 (기본값: 50px)
  src: string;   // 재생할 오디오 파일 경로
}

// PlayButton 컴포넌트 정의
const PlayButton: React.FC<PlayButtonProps> = ({ size = 50, src }) => {
  // audioRef는 <audio> 엘리먼트를 참조하기 위한 ref
  const audioRef = useRef<HTMLAudioElement | null>(null);

  // isPlaying은 현재 재생 중인지 여부를 나타내는 상태
  const [isPlaying, setIsPlaying] = useState(false);

  // 오디오가 끝났을 때 자동으로 isPlaying을 false로 바꿔주는 로직
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    // 오디오가 끝났을 때 실행되는 함수
    const handleEnded = () => {
      setIsPlaying(false); // 버튼 아이콘을 재생 아이콘으로 되돌림
    };

    // 'ended' 이벤트에 리스너 등록
    audio.addEventListener('ended', handleEnded);

    // 컴포넌트 언마운트 시 이벤트 리스너 제거
    return () => {
      audio.removeEventListener('ended', handleEnded);
    };
  }, []);

  // 버튼 클릭 시 실행되는 함수
  const handleClick = () => {
    const audio = audioRef.current;
    if (!audio) return;

    if (isPlaying) {
      // 재생 중일 경우 → 일시정지
      audio.pause();
      setIsPlaying(false);
    } else {
      // 일시정지 상태일 경우 → 재생 시작
      audio.play();
      setIsPlaying(true);
    }
  };

  return (
    <>
      {/* 원형의 재생/일시정지 버튼 */}
      <button
        onClick={handleClick}
        style={{
          width: size,                       // 버튼 너비
          height: size,                      // 버튼 높이
          borderRadius: '50%',              // 원형 모양
          backgroundColor: '#ddd',          // 배경색
          border: '2px solid black',        // 테두리
          display: 'flex',                  // 아이콘을 가운데 정렬
          alignItems: 'center',
          justifyContent: 'center',
          padding: 0,
          cursor: 'pointer',                // 마우스를 올렸을 때 포인터 표시
        }}
      >
        {/* 상태에 따라 아이콘 변경 */}
        {isPlaying ? (
          // 일시정지 아이콘 (흰색 직사각형 2개)
          <svg
            width={size * 0.5}
            height={size * 0.5}
            viewBox="0 0 100 100"
            xmlns="http://www.w3.org/2000/svg"
          >
            <rect x="25" y="20" width="15" height="60" fill="white" />
            <rect x="60" y="20" width="15" height="60" fill="white" />
          </svg>
        ) : (
          // 재생 아이콘 (보라색 삼각형)
          <svg
            width={size * 0.5}
            height={size * 0.5}
            viewBox="0 0 100 100"
            xmlns="http://www.w3.org/2000/svg"
          >
            <polygon
              points="30,20 30,80 80,50"
              fill="blueviolet"
              stroke="black"
              strokeWidth="2"
            />
          </svg>
        )}
      </button>

      {/* 실제 오디오 요소 (사용자에게 보이지 않음) */}
      <audio
        ref={audioRef}    // useRef를 통해 제어
        src={src}         // 재생할 오디오 파일 경로
        preload="auto"    // 브라우저가 미리 로딩하도록 설정
      />
    </>
  );
};

export default PlayButton;
