// 의사가 환자를 검색해서 자신과 연결할수 있게 하는페이지
// 검색할때 의사가 아이디만 검색할지 이름만 검색할지 전화번호검색은 되게할지 
// 이런거 못정해서 코드가 완전한 상태가 아님 수정이 반드시 필요함
"use client";

import React, { useState } from "react";

interface PatientSearchBarProps {
  onSearch: (query: string) => void;
  placeholder?: string;
}

const PatientSearchBar: React.FC<PatientSearchBarProps> = ({
  onSearch,
  placeholder = "환자 이름 또는 ID를 입력하세요",
}) => {
  const [query, setQuery] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSearch(query.trim());
  };

  return (
    <form onSubmit={handleSubmit} style={searchFormStyle}>
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={placeholder}
        style={inputStyle}
      />
      <button type="submit" style={buttonStyle}>
        검색
      </button>
    </form>
  );
};

// 스타일 정의
const searchFormStyle: React.CSSProperties = {
  display: "flex",
  alignItems: "center",
  marginBottom: "1rem",
};

const inputStyle: React.CSSProperties = {
  flex: 1,
  padding: "8px 12px",
  fontSize: "16px",
  border: "1px solid #ccc",
  borderRadius: "4px 0 0 4px",
};

const buttonStyle: React.CSSProperties = {
  padding: "8px 16px",
  fontSize: "16px",
  border: "1px solid #113172",
  backgroundColor: "red",
  color: "white",
  borderRadius: "0 4px 4px 0",
  cursor: "pointer",
};

export default PatientSearchBar;
