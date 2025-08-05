'use client';

import { useState, useRef } from 'react';
import { useAudioConverter } from '@/hooks/useAudioConverter'; // useAudioConverter 훅 임포트
import { useTestStore } from '@/store/testStore';
import Container from "../atoms/container";
import Text from "../atoms/text";
import RecordButton from "../atoms/recordButton";
import WaveformVisualizer from "../atoms/waveformVisualizer";
import MoveButton from '../atoms/moveButton';
import SubmitButton from '../atoms/submitButton';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import TestPaperweight from '../organisms/testPaperweight';

interface TestRecordProps {
  testtype: string;
};

export default function TestRecord({
  testtype = "voice_a", // 기본값을 "ah"로 설정
}: TestRecordProps) {
  const [isRecording, setIsRecording] = useState(false);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [wavAudioUrl, setWavAudioUrl] = useState<string | null>(null); // WAV 파일 URL 상태 추가
  const [wavBlob, setWavBlob] = useState<Blob | null>(null);
  const [decibelHistory, setDecibelHistory] = useState<number[]>([]);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const audioContextRef = useRef<AudioContext | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const animationFrameRef = useRef<number | null>(null);
  const router = useRouter();

  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL+"/screening";

  const { convertToWav } = useAudioConverter(); // 훅 사용

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: false,
          noiseSuppression: false,
          autoGainControl: false,
        },
      });

      audioContextRef.current = new window.AudioContext();
      const source = audioContextRef.current.createMediaStreamSource(stream);
      analyserRef.current = audioContextRef.current.createAnalyser();
      analyserRef.current.fftSize = 256;
      source.connect(analyserRef.current);

      mediaRecorderRef.current = new MediaRecorder(stream);
      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };
      mediaRecorderRef.current.onstop = async () => { // async로 변경
        if (audioChunksRef.current.length === 0) return;
        const originalAudioBlob = new Blob(audioChunksRef.current, { type: audioChunksRef.current[0].type });
        const originalUrl = URL.createObjectURL(originalAudioBlob);
        setAudioUrl(originalUrl);
        audioChunksRef.current = [];

        // WAV로 변환
        try {
          const convertedWavBlob = await convertToWav(originalAudioBlob);
          const wavUrl = URL.createObjectURL(convertedWavBlob); // WAV 파일 URL 생성
          setWavAudioUrl(wavUrl); // WAV 파일 URL 상태 저장
          setWavBlob(convertedWavBlob);
          console.log("Converted WAV Blob:", convertedWavBlob);

        } catch (error) {
          console.error("Error converting to WAV:", error);
        }
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      setAudioUrl(null);
      setWavAudioUrl(null); // 녹음 시작 시 WAV URL 초기화
      setWavBlob(null);
      setDecibelHistory([]); // 녹음 시작 시 기록 초기화
      visualize();

      setTimeout(() => {
        stopRecording();
      }, 5000);
    } catch (error) {
      console.error("Error starting recording:", error);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
      mediaRecorderRef.current.stop();
    }
    if (audioContextRef.current && audioContextRef.current.state !== 'closed') {
      audioContextRef.current.close();
    }
    if (animationFrameRef.current) {
      cancelAnimationFrame(animationFrameRef.current);
    }
    setIsRecording(false);
  };

  const visualize = () => {
    if (analyserRef.current) {
      const bufferLength = analyserRef.current.frequencyBinCount;
      const dataArray = new Uint8Array(bufferLength);
      const getDecibels = () => {
        analyserRef.current?.getByteFrequencyData(dataArray);
        let sum = 0;
        for (let i = 0; i < bufferLength; i++) {
          sum += dataArray[i];
        }
        let average = sum / bufferLength;
        const currentDecibel = Math.max(-100, average - 120); // 데시벨 값 조정
        setDecibelHistory(prev => [...prev, currentDecibel]);
        animationFrameRef.current = requestAnimationFrame(getDecibels);
      };
      getDecibels();
    }
  };

  const handleSuccess = async (data: any) => {
    console.log("handleSubmit called with data:", data);
    // You can use the 'data' received from the SubmitButton if needed
    const nextTest = testtype === 'voice_a' ? "/test/sentencetest" : "/test/result";
    router.push(nextTest);
  };

  let testWord = "테스트 유형이 잘못되었습니다.";
  let nextTest = "/test/sentencetest"

  if (testtype === "ah") {
    testWord = "5초간 \"아\" 발음"
  } else if (testtype === "sentence") {
    const { testMessages } = useTestStore.getState();
    nextTest = "/test/result"
    if (testMessages && testMessages.length > 0) {
      testWord = testMessages[0];
    } else {
      testWord = "문장 테스트 데이터가 없습니다.";
    }
  }

  const payload = {
    "recording_type":testtype,
    "voice_file":""
  }

  return (
    <Container backgroundColor="beige" borderRadius="30px" padding="20px">
      <Text>{testWord}</Text>
      <div style={{ display: "flex", alignItems: 'center' }}>
        <RecordButton isRecording={isRecording} onClick={isRecording ? stopRecording : startRecording} />
        <WaveformVisualizer isRecording={isRecording} decibelHistory={decibelHistory} />
      </div>
      {audioUrl && (
        <div>
          <Text>녹음 완료!</Text>
          <a href={audioUrl} download="recording.webm">원본 다운로드 (.webm)</a>
          <SubmitButton value="제출하기" width="auto" onSuccess={handleSuccess} url='beApiUrl' payload={payload} />
        </div>
      )}
      {wavAudioUrl && (
        <div>
          <a href={wavAudioUrl} download="recording.wav">WAV 다운로드 (.wav)</a>
        </div>
      )}
      <Link href={nextTest}><MoveButton value='개발자용, 다음 테스트로' /></Link>
    </Container>
  );
}