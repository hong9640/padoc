'use client';

import { useEffect, useState } from 'react';
import { useTestStore } from '@/store/testStore';
import TestPaperweight from "@/components/organisms/testPaperweight";
import MoveButton from "@/components/atoms/moveButton";
import Link from "next/link";
import { useRouter } from 'next/navigation';

export default function PaperweightPage() {
  const reset = useTestStore((state) => state.reset);
  const answers = useTestStore((state) => state.answers);
  const router = useRouter();

  useEffect(() => {
    reset();
  }, [reset]);

  const yesCount = Object.values(answers).filter(answer => answer === 'yes').length;

  const handleSubmit = () => {
    const missingQuestions: number[] = [];
    for (let i = 1; i <= 9; i++) {
      if (!answers[`q${i}`]) {
        missingQuestions.push(i);
      }
    }

    if (missingQuestions.length > 0) {
      alert(`다음 문진에 답변하지 않았습니다: ${missingQuestions.join(', ')}번`);
    } else {
      // 모든 질문에 답변했을 경우 다음 페이지로 이동
      router.push('/test/ahTest');
    }
  };

  return (
    <main>
      <TestPaperweight />
      <div style={{ textAlign: "center", marginTop: "20px" }}>
        <p>"예"라고 답한 문항 수: {yesCount}</p>
        <button
          onClick={handleSubmit}
          style={{
            minHeight: 'auto',
            width: 'auto',
            backgroundColor: '#113172',
            color: 'white',
            fontSize: '1rem',
            borderRadius: '6px',
            border: 'none',
            cursor: 'pointer',
            padding: '0.5rem',
            whiteSpace: 'normal',
            wordBreak: 'break-word',
            textAlign: 'center',
            margin: '10px',
          }}
        >
          제출하기
        </button>
        <Link href={"/"}><MoveButton value="초기 화면으로" width="auto" margin='10px' /></Link>
      </div>
    </main>
  );
}