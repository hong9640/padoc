// ✅ submitButton.tsx 수정: onClick 콜백 추가로 재사용성과 유연성 향상

"use client";

interface SubmitButtonProps {
  url?: string;
  payload?: Record<string, any>;
  value?: string;
  height?: string;
  width?: string;
  backgroundColor?: string;
  color?: string;
  fontSize?: string;
  borderRadius?: string;
  border?: string;
  onSuccess?: (data: any) => void; // 추가: 로그인 성공 시 처리할 함수
  onError?: (error: any) => void;   // 추가: 로그인 실패 시 처리할 함수
}

export default function SubmitButton({
  url,
  payload,
  value = "제출",
  height = "40px",
  width = "100px",
  backgroundColor = "#113172",
  color = "white",
  fontSize = "1rem",
  borderRadius = "6px",
  border = "none",
  onSuccess,
  onError,
}: SubmitButtonProps) {
  const handleSubmit = async () => {
    if (!url) {
      console.warn("⚠️ URL이 제공되지 않아 요청이 실행되지 않았습니다.");
      return;
    }

    try {
      const response = await fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload || {}),
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || "서버 응답 오류");
      }

      const data = await response.json();
      console.log("서버 응답:", data);
      if (onSuccess) onSuccess(data);
    } catch (error) {
      console.error("제출 실패:", error);
      if (onError) onError(error);
    }
  };

  return (
    <input
      type="button"
      value={value}
      onClick={handleSubmit}
      style={{
        height,
        width,
        backgroundColor,
        color,
        fontSize,
        borderRadius,
        border,
        cursor: "pointer",
      }}
    />
  );
}
