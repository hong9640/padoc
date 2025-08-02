'use client';
import { useRouter } from 'next/navigation';

interface MoveButtonProps {
  url?: string;
  value?: string;
  height?: string;
  width?: string;
  backgroundColor?: string;
  color?: string;
  fontSize?: string;
  borderRadius?: string;
  border?: string;
}

export default function MoveButton({
  url = '#',
  value = '이동',
  height = '40px',
  width = '100px',
  backgroundColor = '#113172',
  color = 'white',
  fontSize = '1rem',
  borderRadius = '6px',
  border = 'none',
}: MoveButtonProps) {
  const router = useRouter();

  const handleClick = () => {
    router.push(url);
  };

  return (
    <input
      type="button"
      value={value}
      onClick={handleClick}
      style={{
        height,
        width,
        backgroundColor,
        color,
        fontSize,
        borderRadius,
        border,
        cursor: 'pointer'
      }}
    />
  );
}
