'use client'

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
}

export default function SubmitButton({
  url,
  payload,
  value = '제출',
  height = '40px',
  width = '100px',
  backgroundColor = '#113172',
  color = 'white',
  fontSize = '1rem',
  borderRadius = '6px',
  border = 'none',
}: SubmitButtonProps) {
  const handleSubmit = async () => {
    if (!url) {
      console.warn('⚠️ URL이 제공되지 않아 요청이 실행되지 않았습니다.');
      return;
    }

    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload || {}), // payload가 없으면 빈 객체 전송
      });

      if (!response.ok) {
        throw new Error('서버 응답 오류');
      }

      const data = await response.json();
      console.log('서버 응답:', data);
    } catch (error) {
      console.error('제출 실패:', error);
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
        cursor: 'pointer',
      }}
    />
  );
}
