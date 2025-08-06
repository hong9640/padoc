'use client';

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import useUserStore from "@/store/userStore";
import NavBar from "@/components/molecules/navBar";
import LogoutButton from "@/components/atoms/logout";
import SubmitButton from "@/components/atoms/submitButton";

interface CommonUserProfile {
  login_id: string;
  full_name: string;
  email: string;
  phone_number: string;
  role: "doctor" | "patient";
  address: string;
  gender: string;
  age: number;
  account_id: number;
}

const doctorTabs = [
  { label: '대시보드', path: '/doctor/dashboard' },
  { label: '개인정보', path: '/doctor/profile' },
];

export default function DoctorDashboardPage() {
  const [connectedPatients, setConnectedPatients] = useState<CommonUserProfile[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { userData, setUser } = useUserStore();
  const router = useRouter();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;
   const handleRequestConnection = async () => {
    router.push("/doctor/connection/request"); // ✅ 연결 요청 페이지로 이동
  };

  useEffect(() => {
    const fetchData = async () => {
      const accessToken = typeof window !== "undefined" ? localStorage.getItem("access_token") : null;
      if (!accessToken) {
        router.push("/login");
        return;
      }

      setLoading(true);
      try {
        if (!userData) {
          const profileRes = await fetch(`${beApiUrl}/users/profile`, {
            method: "GET",
            headers: {
              Authorization: `Bearer ${accessToken}`,
              "Content-Type": "application/json",
            },
          });

          if (!profileRes.ok) {
            throw new Error("프로필 정보를 불러오지 못했습니다.");
          }

          const profileData = await profileRes.json();
          setUser(profileData);
        }

        const connectionsRes = await fetch(`${beApiUrl}/users/connections`, {
          method: "GET",
          headers: {
            Authorization: `Bearer ${accessToken}`,
            "Content-Type": "application/json",
          },
        });

        if (!connectionsRes.ok) {
          throw new Error("연결된 환자 목록을 불러오지 못했습니다.");
        }

        const patientsData = await connectionsRes.json();
        setConnectedPatients(patientsData);

      } catch (err: any) {
        setError(err.message || "데이터를 불러오는 중 오류 발생");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [router, beApiUrl, setUser, userData]);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        {userData ? (
          <h1>{userData.full_name}님, 안녕하세요!</h1>
        ) : (
          <h1>의사 대시보드</h1>
        )}
        <LogoutButton />
      </div>
            
      <NavBar tabs={doctorTabs} />
      <SubmitButton
        value="환자 연결 신청하러 가기"
        onClick={async () => {
          router.push("/doctor/connection");
          return {}; // onSuccess에서 에러 안 나도록 더미 객체 반환
        }}
        onSuccess={() => console.log("페이지 이동 성공")}
        onError={(err) => console.error("페이지 이동 실패:", err)}
        height="40px"
        width="100%"
        backgroundColor="#113172"
        color="white"
        fontSize="1rem"
        borderRadius="8px"
        border="none"
      />


      <div style={{ padding: "2rem" }}>
        <h2 style={{ color: "#113172", marginTop: "2rem" }}>연결된 환자 목록</h2>
        {loading && <p>환자 목록을 불러오는 중입니다...</p>}
        {error && <p style={{ color: "red" }}>{error}</p>}
        {!loading && !error && (
          <div>
            {connectedPatients.length > 0 ? (
              <ul>
                {connectedPatients.map((patient) => (
                  <li key={patient.account_id}>{patient.full_name} ({patient.email})</li>
                ))}
              </ul>
            ) : (
              <p>연결된 환자가 없습니다.</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
