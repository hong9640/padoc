"use client";

import React from "react";

interface Props {
  onClick: () => void;
}

const AcceptButton: React.FC<Props> = ({ onClick }) => {
  const handleClick = () => {
    if (window.confirm("정말 수락하시겠습니까?")) {
      onClick();
    }
  };

  return (
    <button
      onClick={handleClick}
      style={{
        backgroundColor: "lightgreen",
        padding: "0.5rem",
        borderRadius: "4px",
        border: "none",
        cursor: "pointer",
      }}
    >
      ✅
    </button>
  );
};

export default AcceptButton;
