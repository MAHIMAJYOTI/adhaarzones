/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Remove standalone output for Vercel deployment
  // output: 'standalone',
  // CSV files are loaded via fetch, not webpack
  // No need for csv-loader
}

module.exports = nextConfig

