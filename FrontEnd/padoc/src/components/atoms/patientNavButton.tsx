"use client";

import React from "react";

interface PatientNavButtonProps {
  id: number;
  fullName: string;
  isActive: boolean;
  onClick: (id: number) => void;
}

const PatientNavButton: React.FC<PatientNavButtonProps> = ({
  id,
  fullName,
  isActive,
  onClick,
}) => {
  return (
    <button
      onClick={() => onClick(id)}
      style={{
        width: "140px",
        padding: "8px 12px",
        border: isActive ? "3px solid var(--ink-strong)" : "2px solid var(--gray-dark)",
        borderRadius: "8px",
        backgroundColor: "var(--card)",
        color: "var(--text)",
        fontSize: "14px",
        textAlign: "left",
        whiteSpace: "nowrap",
        overflow: "hidden",
        textOverflow: "ellipsis",
        cursor: "pointer",
      }}
      title={fullName}
    >
      {fullName} {id}
    </button>
  );
};

export default PatientNavButton;
