'use client';

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import useUserStore from "@/store/userStore"; // 1. Zustand 스토어 import
import Label from "@/components/atoms/label";
import TextInputForm from "@/components/atoms/textInputForm";
import PasswordInputForm from "@/components/atoms/passwordInputForm";
import SubmitButton from "@/components/atoms/submitButton";
import MoveButton from "@/components/atoms/moveButton";

const LoginComponent = () => {
  const [id, setId] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();
  const setUser = useUserStore((state) => state.setUser); // 2. 스토어의 setUser 액션 가져오기

  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  const handleLogin = async () => {
    try {
      setError(null); // 에러 메시지 초기화
      const loginData = { login_id: id, password };

      // --- 1. 로그인 요청으로 토큰 받기 ---
      const res = await fetch(beApiUrl + "/auth/sessions", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(loginData),
      });

      if (!res.ok) {
        throw new Error("아이디 또는 비밀번호가 틀렸습니다.");
      }

      const data = await res.json();
      const { access_token, role, account_id } = data;

      // --- 2. 로컬 스토리지에 토큰 및 정보 저장 ---
      localStorage.setItem("access_token", access_token);
      localStorage.setItem("role", role);
      localStorage.setItem("account_id", String(account_id));

      // --- 3. 토큰으로 사용자 정보 요청 ---
      const userRes = await fetch(beApiUrl + "/users/profile", { // 사용자 정보 API 엔드포인트
        method: "GET",
        headers: {
          "Authorization": `Bearer ${access_token}`,
        },
      });

      if (!userRes.ok) {
        throw new Error("사용자 정보를 가져오는데 실패했습니다.");
      }

      const userData = await userRes.json();

      // --- 4. Zustand 스토어에 사용자 정보 저장 ---
      console.log('Saving user data to store:', userData); // <-- 데이터 저장 직전 로그 추가
      setUser(userData); 

      alert("로그인 성공!");

      // --- 5. 역할에 따라 페이지 이동 ---
      if (role === "patient") {
        router.push("/patient/dashboard");
      } else if (role === "doctor") {
        router.push("/doctor/dashboard");
      } else {
        throw new Error("알 수 없는 사용자 역할입니다.");
      }

      return data; // SubmitButton의 onSuccess를 위해 반환

    } catch (err: any) {
      console.error("로그인 에러:", err);
      setError(err.message || "서버 오류가 발생했습니다. 다시 시도해주세요.");
    }
  };

  return (
    <div
      style={{
        height: "auto",
        width: "auto",
        backgroundColor: "#e3f2fd",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        padding: "1rem",
      }}
    >
      <div
        style={{
          backgroundColor: "#f4f6f9",
          padding: "2rem",
          borderRadius: "16px",
          boxShadow: "0 4px 12px rgba(0,0,0,0.1)",
          width: "100%",
          maxWidth: "400px",
        }}
      >
        <h2 style={{ textAlign: "center", marginBottom: "1.5rem", color: "#113172" }}>로그인</h2>

        <div style={{ marginBottom: "1rem" }}>
          <Label htmlFor="login_id">아이디</Label>
          <TextInputForm id="login_id" placeholder="아이디 입력" onChange={(e) => setId(e.target.value)} />
        </div>

        <div style={{ marginBottom: "1rem" }}>
          <Label htmlFor="password">비밀번호</Label>
          <PasswordInputForm id="password" placeholder="비밀번호 입력" onChange={(e) => setPassword(e.target.value)} />
        </div>

        {error && <div style={{ color: "red", marginBottom: "1rem" }}>{error}</div>}

        <SubmitButton
          value="로그인"
          onClick={handleLogin}
          onError={(err) => console.error("로그인 실패:", err)}
          onSuccess={(data) => console.log("로그인 성공:", data)}
          height="40px"
          width="100%"
          backgroundColor="#113172"
          color="white"
          fontSize="1rem"
          borderRadius="8px"
          border="none"
        />

        <MoveButton
          url="/signup"
          value="회원가입 하러가기"
          width="100%"
          backgroundColor="#ccc"
          color="#000"
          fontSize="0.9rem"
          margin="1rem 0 0 0"
        />
      </div>
    </div>
  );
};

export default LoginComponent;