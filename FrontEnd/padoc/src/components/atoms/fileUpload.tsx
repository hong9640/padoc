"use client";

import { useRef, useState } from 'react';
import { useAudioConverter } from '@/hooks/useAudioConverter';
import { useRouter } from 'next/navigation';
import { useTestStore } from '@/store/testStore';


interface FileUploadProps {
  apiUrl: string;
  recording_type: string;
  onSubmitStart?: () => void;
  onSubmitEnd?: () => void;
}

export default function FileUpload({ apiUrl, recording_type, onSubmitStart, onSubmitEnd }: FileUploadProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [originalFile, setOriginalFile] = useState<File | null>(null);
  const [wavFile, setWavFile] = useState<Blob | null>(null);
  const [wavFileUrl, setWavFileUrl] = useState<string | null>(null);

  const { convertToWav } = useAudioConverter();

  const router = useRouter();

  const { voice_ah, setVoiceAh } = useTestStore();
  const { voice_sentence, setVoiceSentence } = useTestStore();

  let nextRoute = ''
  if (recording_type === 'voice_ah') {
    nextRoute = '/test/sentencetest'
  } else if (recording_type === 'voice_sentence') {
    nextRoute = '/test/result'
  }


  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      // 오디오 파일 또는 video/webm 파일만 허용
      if (!selectedFile.type.startsWith('audio/') && selectedFile.type !== 'video/webm') {
        alert('오디오 파일 (또는 WebM 비디오 파일)만 업로드할 수 있습니다.');
        handleClearFile();
        return;
      }

      setFileName(selectedFile.name);
      setOriginalFile(selectedFile);
      setWavFile(null);
      setWavFileUrl(null);

      console.log("Selected file type:", selectedFile.type);

      try {
        let processedFile: Blob = selectedFile;
        if (selectedFile.type !== 'audio/wav') {
          console.log("Converting to WAV...");
          processedFile = await convertToWav(selectedFile);
          console.log("Conversion complete. Converted file type:", processedFile.type);
        }
        setWavFile(processedFile);
        setWavFileUrl(URL.createObjectURL(processedFile));

      } catch (error) {
        console.error("Error processing audio file:", error);
        alert('오디오 파일 처리 중 오류가 발생했습니다.');
        handleClearFile();
      }
    }
  };

  const handleClearFile = () => {
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
    setFileName(null);
    setOriginalFile(null);
    setWavFile(null);
    setWavFileUrl(null);
  };

  const handleSubmit = async () => {
    if (!wavFile) return;

    onSubmitStart?.();

    try {
      const formData = new FormData();
      formData.append('voice_file', wavFile, fileName ? fileName.replace(/\.[^/.]+$/, ".wav") : "uploaded_audio.wav");
      formData.append('recording_type', recording_type)

      const response = await fetch(apiUrl, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('업로드 실패');
      }

      const data = await response.json();
      if (recording_type === "voice_ah") {
        setVoiceAh(data);
      } else if (recording_type === "voice_sentence") {
        setVoiceSentence(data);
      }

      alert('파일 업로드 성공!');
      handleClearFile();
      router.push(nextRoute);
    } catch (error) {
      console.error(error);
      alert('파일 업로드 중 오류가 발생했습니다.');
    } finally {
      onSubmitEnd?.();
    }
  };

  return (
    <div className="flex flex-col gap-4 p-4 bg-gray-100 border rounded-md w-full max-w-lg">
      <div className="flex items-center space-x-4">
        {/* 파일 선택 버튼 */}
        <label
          htmlFor="file"
          className="px-4 py-2 bg-blue-600 text-white rounded cursor-pointer hover:bg-blue-700 transition"
        >
          파일 선택
        </label>

        {/* 실제 input은 숨김 */}
        <input
          type="file"
          accept="audio/*" // 오디오 파일만 받도록 제한
          id="file"
          name="file"
          ref={fileInputRef}
          onChange={handleFileChange}
          className="hidden"
        />

        {/* 선택한 파일 이름 및 취소 버튼 */}
        {fileName && (
          <div className="flex items-center space-x-2">
            <span className="text-sm text-gray-700 truncate max-w-[200px]">{fileName}</span>
            <button
              onClick={handleClearFile}
              className="text-xs text-red-500 hover:text-red-700"
              title="선택 취소"
              style={{ cursor: 'pointer' }}
            >
              ✕
            </button>
          </div>
        )}
      </div>

      {/* 변환된 WAV 파일 다운로드 링크 (테스트용) */}
      {wavFileUrl && (
        <div className="text-center">
          <a href={wavFileUrl} download={fileName ? fileName.replace(/\.[^/.]+$/, ".wav") : "converted_audio.wav"} className="text-blue-500 hover:underline">
            변환된 WAV 파일 다운로드
          </a>
        </div>
      )}

      {/* 제출 버튼 */}
      <button
        onClick={handleSubmit}
        disabled={!wavFile}
        className={`px-4 py-2 rounded text-white transition ${!wavFile ? 'bg-gray-400 cursor-not-allowed' : 'bg-green-600 hover:bg-green-700'
          }`}
      >
        제출
      </button>
    </div>
  );
}
