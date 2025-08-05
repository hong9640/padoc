// 네비게이션바 버튼을 클릭했을때 해당화면으로 콘텐츠가 전환되도록하는것
// (summary, data, graph, personal)
// 전체 구조 (상단 로고, 네비바, 콘텐츠 영역)

"use client";

import React, { useState } from "react";
import NavBar from "@/components/molecules/navBar";

const DoctorPageLayout: React.FC = () => {
  const [activeTab, setActiveTab] = useState("Summary");

  const renderContent = () => {
    switch (activeTab) {
      case "Summary":
        return <div>요약 내용입니다.</div>;
      case "Data":
        return <div>데이터 테이블입니다.</div>;
      case "Graph":
        return <div>그래프 시각화입니다.</div>;
      case "Personal":
        return <div>개인 정보 탭입니다.</div>;
      default:
        return null;
    }
  };

  return (
    <div style={{ padding: "1rem" }}>
      <h1>DummyDoctor 님의 페이지</h1>
      <NavBar activeTab={activeTab} onChangeTab={setActiveTab} />
      <div>{renderContent()}</div>
    </div>
  );
};

export default DoctorPageLayout;
