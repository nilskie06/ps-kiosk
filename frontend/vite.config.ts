import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import { cpSync } from 'fs'

// Font data PDF.js loads at runtime, served from /pdfjs/
const copyPdfAssets = () => ({
  name: 'copy-pdfjs-assets',
  // runs before the dev server lists the public folder
  configResolved() {
    for (const dir of ['cmaps', 'standard_fonts']) {
      cpSync(`node_modules/pdfjs-dist/${dir}`, `public/pdfjs/${dir}`, { recursive: true })
    }
  }
})

export default defineConfig({
  plugins: [vue(), copyPdfAssets()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  server: {
    port: 5173,
    host: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8001',
        changeOrigin: true
      }
    }
  }
})
