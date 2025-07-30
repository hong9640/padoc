import React from 'react';

interface ContainerProps {
  height?: string;
  width?: string;
  backgroundColor?: string;
  children?: React.ReactNode;
}

export default function Container({
  height = 'auto',
  width = '100%',
  backgroundColor = 'white',
  children,
}: ContainerProps) {
  return (
    <div style={{ height, width, backgroundColor }}>
      {children}
    </div>
  );
}
