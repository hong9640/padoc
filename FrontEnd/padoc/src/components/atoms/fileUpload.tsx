"use client";

import { useRef, useState } from 'react';

interface FileUploadProps {
  apiUrl: string;
  onSubmitStart?: () => void;
  onSubmitEnd?: () => void;
}

export default function FileUpload({ apiUrl, onSubmitStart, onSubmitEnd }: FileUploadProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFileName(selectedFile.name);
      setFile(selectedFile);
    }
  };

  const handleClearFile = () => {
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
    setFileName(null);
    setFile(null);
  };

  const handleSubmit = async () => {
    if (!file) return;

    onSubmitStart?.();

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(apiUrl, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('업로드 실패');
      }

      alert('파일 업로드 성공!');
      handleClearFile();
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
          // accept=".wav"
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

      {/* 제출 버튼 */}
      <button
        onClick={handleSubmit}
        disabled={!file}
        className={`px-4 py-2 rounded text-white transition ${
          !file ? 'bg-gray-400 cursor-not-allowed' : 'bg-green-600 hover:bg-green-700'
        }`}
      >
        제출
      </button>
    </div>
  );
}
