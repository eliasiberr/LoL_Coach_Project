/** @type {import('next').NextConfig} */
const nextConfig = {
  transpilePackages: ["@lol-coach/shared", "@lol-coach/ui"],
  // The report PDF route drives a real headless browser; keep playwright out
  // of the server bundle so its native launcher binaries resolve from disk.
  serverExternalPackages: ["playwright", "playwright-core"]
};

export default nextConfig;
