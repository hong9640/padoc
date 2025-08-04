// 연결된 의사 목록을 보여주고 연결을 끊는 기능을 제공

"use client";

import React, { useState } from "react";
import ConnectedDoctorItem from "@/components/molecules/connectedDoctorItem";

// 더미 데이터 예시
const dummyDoctors = [
  { id: 1, name: "김의사" },
  { id: 2, name: "이의사" },
  { id: 3, name: "박의사" },
];

const ConnectedDoctorList = () => {
  const [connectedDoctors, setConnectedDoctors] = useState(dummyDoctors);

  const handleDisconnect = (doctorId: number) => {
    const confirmDisconnect = window.confirm("정말 연결을 해제하시겠습니까?");
    if (!confirmDisconnect) return;

    // ✅ 이 부분이 핵심입니다: 특정 doctorId만 필터링해서 제거
    setConnectedDoctors((prev) => prev.filter((doc) => doc.id !== doctorId));
  };

  return (
    <div>
      <h2>연결된 의사 목록</h2>
      {connectedDoctors.map((doctor) => (
        <ConnectedDoctorItem
          key={doctor.id}
          doctorId={doctor.id}
          doctorName={doctor.name}
          onDisconnect={handleDisconnect}
        />
      ))}
    </div>
  );
};

export default ConnectedDoctorList;
