import type { NextConfig } from "next";

const nextConfig = {
  // Docker 배포를 위한 standalone 출력 설정
  output: 'standalone',
  
  // ESLint 설정
  eslint: {
    // Warning during builds, error during development
    ignoreDuringBuilds: false,
  },
};

export default nextConfig;
