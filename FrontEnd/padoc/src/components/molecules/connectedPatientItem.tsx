// ✅ 역할: 이미 연결 완료된 환자 항목

// ✅ 구성: patientName + ❌ 버튼 (RejectButton 대신 직접 구현)

// ✅ 동작: 연결 해제 확인 후 상태 이동

// ✅ ConnectedPatientItem.tsx (Molecule)
"use client";

import React from "react";
import RejectButton from "@/components/atoms/rejectButton";

interface Props {
  patientName: string;
  onDisconnect: () => void;
}

const ConnectedPatientItem: React.FC<Props> = ({ patientName, onDisconnect }) => {
  const handleClick = () => {
    const confirmed = window.confirm("정말 연결을 해제하시겠습니까?");
    if (confirmed) {
      onDisconnect();
    }
  };

  return (
    <div
      style={{
        backgroundColor: "#e8f5e9",
        borderRadius: "8px",
        padding: "0.5rem",
        marginBottom: "0.5rem",
        display: "flex",
        justifyContent: "space-between",
      }}
    >
      <span>{patientName}</span>
      <button
        onClick={handleClick}
        style={{
          backgroundColor: "#ff9999",
          padding: "0.5rem",
          borderRadius: "4px",
          border: "none",
          cursor: "pointer",
        }}
      >
        ❌
      </button>
    </div>
  );
};

export default ConnectedPatientItem;
