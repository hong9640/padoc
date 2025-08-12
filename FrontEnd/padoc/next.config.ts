import type { NextConfig } from "next";

const nextConfig = {
  // Docker 배포를 위한 standalone 출력 설정
  output: 'standalone',
  // 기존 설정이 있다면 유지하고,
  eslint: {
    ignoreDuringBuilds: true, // 🔥 이 줄만 추가!
  },
};

export default nextConfig;
