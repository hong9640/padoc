'use client';

import React from 'react';
import PatientGameGraph, { PatientGameData } from '@/components/atoms/patientGameGraph';

export default function PatientGraphMolecule() {
  const dummyData: PatientGameData[] = [
    { avg_score: 80, progress: 'level1', date: '2025-08-01T00:00:00Z' },
    { avg_score: 80, progress: 'level2', date: '2025-08-02T00:00:00Z' },
    { avg_score: 75, progress: 'level2', date: '2025-08-03T00:00:00Z' },
    { avg_score: 85, progress: 'level3', date: '2025-08-04T00:00:00Z' },
    { avg_score: 83, progress: 'level4', date: '2025-08-10T00:00:00Z' },
    { avg_score: 81, progress: 'level5', date: '2025-08-11T00:00:00Z' },
  ];

  return (
    <div>
      <PatientGameGraph data={dummyData} />
    </div>
  );
}