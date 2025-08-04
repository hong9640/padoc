// 의사 환자 연결기능


// page.tsx
"use client";

import React, { useState } from "react";
import ConnectionRequestItem from "@/components/molecules/connectionRequestItem";
import ConnectedDoctorItem from "@/components/molecules/connectedDoctorItem";

interface Doctor {
  id: number;
  name: string;
}

export default function DoctorConnectionManager() {
  const [requestedDoctors, setRequestedDoctors] = useState<Doctor[]>([
    { id: 1, name: "김의사" },
    { id: 2, name: "이의사" },
  ]);

  const [connectedDoctors, setConnectedDoctors] = useState<Doctor[]>([
    { id: 3, name: "박의사" },
    { id: 4, name: "조의사" },
  ]);

  const handleAccept = (id: number) => {
    const accepted = requestedDoctors.find((doc) => doc.id === id);
    if (accepted) {
      setConnectedDoctors((prev) => [...prev, accepted]);
      setRequestedDoctors((prev) => prev.filter((doc) => doc.id !== id));
    }
  };

  const handleReject = (id: number) => {
    setRequestedDoctors((prev) => prev.filter((doc) => doc.id !== id));
  };

  const handleDisconnect = (id: number) => {
    const confirmDisconnect = window.confirm("정말 연결을 해제하시겠습니까?");
    if (!confirmDisconnect) return;
    setConnectedDoctors((prev) => prev.filter((doc) => doc.id !== id));
  };

  return (
    <div style={{ padding: "1rem" }}>
      <h2>연결 요청한 의사 리스트</h2>
      {requestedDoctors.map((doc) => (
        <ConnectionRequestItem
          key={doc.id}
          doctorName={doc.name}
          onAccept={() => handleAccept(doc.id)}
          onReject={() => handleReject(doc.id)}
        />
      ))}

      <h2>연결된 의사 리스트</h2>
      {connectedDoctors.map((doc) => (
        <ConnectedDoctorItem
          key={doc.id}
          doctorId={doc.id}
          doctorName={doc.name}
          onDisconnect={() => handleDisconnect(doc.id)}
        />
      ))}
    </div>
  );
}