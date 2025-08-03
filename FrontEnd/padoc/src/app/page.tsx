"use client";

import dynamic from "next/dynamic";

// SSR 없이 클라이언트에서만 로드하도록 설정
const DoctorSidebar = dynamic(() => import("@/components/molecules/doctorSidebar"), { ssr: false });

export default function Page() {
  return (
    <div>
      <h1>환자 목록</h1>
      <DoctorSidebar />
    </div>
  );
}
