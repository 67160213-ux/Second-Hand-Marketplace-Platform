/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "standalone",
  reactStrictMode: true,
  images: {
    domains: ["images.unsplash.com", "localhost", "promptpay.io"],
  },
};

module.exports = nextConfig;

