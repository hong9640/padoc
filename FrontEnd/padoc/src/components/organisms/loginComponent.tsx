"use client";

import React, { useState } from "react";
import Label from "@/components/atoms/label";
import TextInputForm from "@/components/atoms/textInputForm";
import PasswordInputForm from "@/components/atoms/passwordInputForm";
import SubmitButton from "@/components/atoms/submitButton";
import MoveButton from "@/components/atoms/moveButton";

const LoginComponent = () => {
  const [id, setId] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  const handleLogin = async () => {
    const loginData = { login_id: id, password };

    const res = await fetch(beApiUrl+"/auth/sessions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(loginData),
    });

    if (!res.ok) {
      setError("로그인 실패: 아이디 또는 비밀번호가 틀렸습니다.");
      throw new Error("로그인 실패");
    }

    const data = await res.json();
    localStorage.setItem("access_token", data.access_token);
    localStorage.setItem("role", data.role);
    localStorage.setItem("account_id", String(data.account_id));
    alert("로그인 성공!");
    // window.location.href = "/";
    return data; // 성공 시 데이터 반환 (SubmitButton이 onSuccess 실행함)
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
