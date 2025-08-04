'use client';

import { useState } from 'react';
import Container from "../atoms/container";
import Text from "../atoms/text";
import RecordButton from "../atoms/recordButton";
import WaveformVisualizer from "../atoms/waveformVisualizer";
import FileUpload from "../atoms/fileUpload";

export default function TestRecord() {
  const [isRecording, setIsRecording] = useState(false);

  const handleRecordClick = () => {
    setIsRecording(prev => !prev);
  };

  return (
    <Container backgroundColor="beige" borderRadius="30px" padding="20px">
      <Text>5초간 "아" 발음</Text>
      <div style={{ display: "flex" }}>
        <div onClick={handleRecordClick}>
          <RecordButton />
        </div>
        <WaveformVisualizer isRecording={isRecording} />
      </div>
      <div>
        <Text>또는 파일 업로드</Text>
        <FileUpload apiUrl="#test" />
      </div>
    </Container>
  );
}