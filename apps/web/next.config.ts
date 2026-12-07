import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Standalone is for Docker images. Netlify / local Windows builds skip it
  // (Windows often blocks the symlink step with EPERM).
  ...(process.env.DOCKER_BUILD === "1" ? { output: "standalone" as const } : {}),
};

export default nextConfig;
