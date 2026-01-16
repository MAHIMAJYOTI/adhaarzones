const path = require('path')

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  webpack: (config) => {
    // Resolve path aliases - __dirname is already the dashboard directory when root is /dashboard
    const rootPath = path.resolve(__dirname)
    
    // Ensure resolve and alias objects exist
    config.resolve = config.resolve || {}
    config.resolve.alias = {
      ...config.resolve.alias,
      '@': rootPath,
    }
    
    return config
  },
}

module.exports = nextConfig
