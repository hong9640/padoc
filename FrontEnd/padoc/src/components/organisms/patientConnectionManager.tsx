// ✅ 역할:
// 검색창과 각 환자 상태에 따른 리스트 3개 그룹 구성
// 상태 변화 처리 (검색/요청/취소/해제) 모두 담당

// ✅ 내부 상태 관리:
// unconnectedPatients – 검색 결과로 나온 환자들
// pendingPatients – 요청 보낸 환자
// connectedPatients – 실제로 연결된 환자

// ✅ 포함 컴포넌트:
// PatientSearchBar (Atom)
// UnconnectedPatientItem / PendingRequestPatientItem / ConnectedPatientItem (Molecules)


// ✅ PatientConnectionManager.tsx (Organism)
"use client";

import React, { useState } from "react";
import UnconnectedPatientItem from "@/components/molecules/unconnectedPatientItem";
import PendingRequestPatientItem from "@/components/molecules/pendingRequestPatientItem";
import ConnectedPatientItem from "@/components/molecules/connectedPatientItem";
import PatientSearchBar from "@/components/atoms/patientSearchBar";

const PatientConnectionManager = () => {
  const [unconnectedPatients, setUnconnectedPatients] = useState<string[]>([]);
  const [pendingPatients, setPendingPatients] = useState<string[]>(["박환자"]);
  const [connectedPatients, setConnectedPatients] = useState<string[]>(["조환자"]);

  const handleSearch = (query: string) => {
    const mockPatients = ["김환자", "이환자"];
    setUnconnectedPatients(mockPatients.filter((name) => name.includes(query)));
  };

  const handleConnect = (name: string) => {
    setUnconnectedPatients((prev) => prev.filter((n) => n !== name));
    setPendingPatients((prev) => [...prev, name]);
  };

  const handleCancelRequest = (name: string) => {
    setPendingPatients((prev) => prev.filter((n) => n !== name));
    setUnconnectedPatients((prev) => [...prev, name]);
  };

  const handleDisconnect = (name: string) => {
    setConnectedPatients((prev) => prev.filter((n) => n !== name));
    setUnconnectedPatients((prev) => [...prev, name]);
  };

  return (
    <div style={{ padding: "1rem" }}>
      <PatientSearchBar onSearch={handleSearch} />

      <h3>🔍 연결되지 않은 환자</h3>
      {unconnectedPatients.map((name) => (
        <UnconnectedPatientItem key={name} patientName={name} onConnect={() => handleConnect(name)} />
      ))}

      <h3>📨 요청 중인 환자</h3>
      {pendingPatients.map((name) => (
        <PendingRequestPatientItem key={name} patientName={name} onCancelRequest={() => handleCancelRequest(name)} />
      ))}

      <h3>✅ 연결된 환자</h3>
      {connectedPatients.map((name) => (
        <ConnectedPatientItem key={name} patientName={name} onDisconnect={() => handleDisconnect(name)} />
      ))}
    </div>
  );
};

export default PatientConnectionManager;