const path = require('path')

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  webpack: (config) => {
    const rootPath = path.resolve(__dirname)
    
    // Ensure resolve and alias objects exist
    config.resolve = config.resolve || {}
    config.resolve.alias = {
      ...config.resolve.alias,
      '@': rootPath,
    }
    
    // Add lib directory to module resolution
    config.resolve.modules = [
      ...(config.resolve.modules || []),
      rootPath,
      path.join(rootPath, 'lib'),
    ]
    
    return config
  },
}

module.exports = nextConfig
