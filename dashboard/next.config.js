const path = require('path')

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  webpack: (config) => {
    // Resolve path aliases - __dirname is already the dashboard directory when root is /dashboard
    const rootPath = path.resolve(__dirname)
    
    // Ensure alias object exists
    if (!config.resolve) {
      config.resolve = {}
    }
    if (!config.resolve.alias) {
      config.resolve.alias = {}
    }
    
    // Set the alias
    config.resolve.alias['@'] = rootPath
    
    // Debug log (will show in Vercel build logs)
    console.log('Webpack alias configured:', {
      '@': rootPath,
      '__dirname': __dirname,
      'cwd': process.cwd()
    })
    
    return config
  },
}

module.exports = nextConfig

