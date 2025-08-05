// 네비게이션바 버튼을 클릭했을때 해당화면으로 콘텐츠가 전환되도록하는것
// (summary, data, graph, personal)
// 네비게이션 버튼 묶음


"use client";

import React from "react";
import NavButton from "@/components/atoms/navButton";

interface Props {
  activeTab: string;
  onChangeTab: (tab: string) => void;
}

const NavBar: React.FC<Props> = ({ activeTab, onChangeTab }) => {
  const tabs = ["Summary", "Data", "Graph", "Personal"];

  return (
    <div style={{ display: "flex", gap: "0.5rem", marginBottom: "1rem" }}>
      {tabs.map((tab) => (
        <NavButton
          key={tab}
          label={tab}
          isActive={activeTab === tab}
          onClick={() => onChangeTab(tab)}
        />
      ))}
    </div>
  );
};

export default NavBar;
