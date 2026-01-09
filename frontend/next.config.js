/** @type {import('next').NextConfig} */

/**
 * Performance Optimizations:
 * - Enabled compression for smaller bundle sizes
 * - SWC minification for faster builds
 * - Image optimization with modern formats
 * - Bundle analyzer integration (optional)
 * - Optimized package imports for tree-shaking
 * - Strict mode for catching issues early
 */
const nextConfig = {
  reactStrictMode: true,

  // === COMPRESSION & BUILD OPTIMIZATION ===
  compress: true,  // Enable gzip compression
  swcMinify: true, // Use SWC for faster minification

  // === IMAGE OPTIMIZATION ===
  images: {
    formats: ['image/avif', 'image/webp'],
    deviceSizes: [640, 750, 828, 1080, 1200, 1920],
    imageSizes: [16, 32, 48, 64, 96, 128, 256],
    minimumCacheTTL: 60 * 60 * 24, // 24 hours
  },

  // === BUNDLE OPTIMIZATION ===
  experimental: {
    // Optimize package imports for better tree-shaking
    optimizePackageImports: ['recharts', 'date-fns', '@tanstack/react-query'],
  },

  // === PERFORMANCE HEADERS ===
  async headers() {
    return [
      {
        source: '/:path*',
        headers: [
          {
            key: 'X-DNS-Prefetch-Control',
            value: 'on'
          },
          {
            key: 'X-Content-Type-Options',
            value: 'nosniff'
          },
        ],
      },
      {
        // Cache static assets aggressively
        source: '/static/:path*',
        headers: [
          {
            key: 'Cache-Control',
            value: 'public, max-age=31536000, immutable',
          },
        ],
      },
      {
        // Cache API responses with stale-while-revalidate
        source: '/api/:path*',
        headers: [
          {
            key: 'Cache-Control',
            value: 'public, s-maxage=60, stale-while-revalidate=300',
          },
        ],
      },
    ];
  },

  // === API PROXY ===
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://localhost:8000/api/:path*',
      },
    ];
  },

  // === WEBPACK OPTIMIZATION ===
  webpack: (config, { dev, isServer }) => {
    // Production optimizations
    if (!dev && !isServer) {
      // Enable chunk splitting for better caching
      config.optimization = {
        ...config.optimization,
        splitChunks: {
          chunks: 'all',
          cacheGroups: {
            // Separate Recharts into its own chunk (large library)
            recharts: {
              test: /[\/]node_modules[\/]recharts[\/]/,
              name: 'recharts',
              priority: 20,
              reuseExistingChunk: true,
            },
            // Separate React Query into its own chunk
            reactQuery: {
              test: /[\/]node_modules[\/]@tanstack[\/]/,
              name: 'react-query',
              priority: 15,
              reuseExistingChunk: true,
            },
            // Common vendor chunk
            vendor: {
              test: /[\/]node_modules[\/]/,
              name: 'vendors',
              priority: 10,
              reuseExistingChunk: true,
            },
          },
        },
      };
    }
    return config;
  },
};

module.exports = nextConfig;
