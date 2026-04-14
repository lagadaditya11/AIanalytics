// =============================================================================
// VITE CONFIGURATION - vite.config.js
// =============================================================================
//
// WHAT IS VITE?
// -------------
// Vite is a modern build tool for frontend applications. It's incredibly fast
// because it uses native ES modules during development (no bundling needed!)
// and only bundles for production.
//
// WHY VITE INSTEAD OF CREATE-REACT-APP?
// --------------------------------------
// - Much faster development server startup
// - Instant hot module replacement (changes appear instantly)
// - Modern ES modules support
// - Better performance
// - Simpler configuration
//
// WHAT THIS FILE DOES:
// --------------------
// Configures how Vite builds and serves our React application.
//
// =============================================================================

import { defineConfig } from 'vite'
// Import Vite's configuration helper

import react from '@vitejs/plugin-react'
// Import the React plugin for Vite
// This handles JSX compilation, React Refresh, etc.

// Export the configuration
export default defineConfig({
  plugins: [react()],
  // The React plugin transforms JSX and enables Fast Refresh
  // (instantly updates the browser when you save a file)
  
  server: {
    port: 5173,
    // Development server runs on port 5173
    // The backend is on port 8000, so no conflict
    
    proxy: {
      // Proxy API requests to the backend during development
      // This avoids CORS issues in development
      '/api': {
        target: 'http://localhost:8000',
        // Where to proxy requests starting with /api
        
        changeOrigin: true,
        // Changes the origin of the request to match the target
        // This helps with virtual hosted sites
        
        secure: false,
        // Don't verify SSL certificate (for dev only)
      },
      
      // Also proxy uploaded files
      '/uploads': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      }
    }
  },
  
  build: {
    outDir: 'dist',
    // Where to put production build files
    
    sourcemap: true,
    // Generate source maps for debugging
  }
})
