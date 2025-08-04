import React from 'react';

interface ContainerProps {
  height?: string;
  width?: string;
  backgroundColor?: string;
  border?: string;
  borderRadius?: string;
  padding?: string;
  margin?: string;
  centered?: boolean;
  display?: string;
  children?: React.ReactNode;
}

export default function Container({
  height = 'auto',
  width = '100%',
  backgroundColor = 'white',
  border,
  borderRadius,
  padding = '1rem',
  margin,
  centered = true,
  display = 'block',
  children,
}: ContainerProps) {
  const computedMargin = centered ? '0 auto' : margin;

  return (
    <div
      style={{
        height,
        width,
        backgroundColor,
        border,
        borderRadius,
        padding,
        margin: computedMargin,
        display,
      }}
    >
      {children}
    </div>
  );
}
