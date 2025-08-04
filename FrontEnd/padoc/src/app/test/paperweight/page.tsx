'use client';

import { useEffect } from 'react';
import { useTestStore } from '@/store/testStore';
import TestPaperweight from "@/components/organisms/testPaperweight";

export default function PaperweightPage() {
  const reset = useTestStore((state) => state.reset);

  useEffect(() => {
    reset();
  }, [reset]);

  return (
    <TestPaperweight />
  );
}