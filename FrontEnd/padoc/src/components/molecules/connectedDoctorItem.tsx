// 개별 **의사 정보(이름)**를 보여주고
// ❌ 버튼을 누르면 연결 해제 요청을 상위 컴포넌트에 전달합니다.

import React from "react";

interface Props {
  doctorId: number;
  doctorName: string;
  onDisconnect: (doctorId: number) => void;
}

const ConnectedDoctorItem: React.FC<Props> = ({
  doctorId,
  doctorName,
  onDisconnect,
}) => {
  return (
    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "8px" }}>
      <span>{doctorName}</span>
      <button onClick={() => onDisconnect(doctorId)} style={{
          cursor: "pointer",
          backgroundColor: "transparent",
          border: "none",
          fontSize: "1rem",
        }}>❌</button>
    </div>
  );
};

export default ConnectedDoctorItem;
