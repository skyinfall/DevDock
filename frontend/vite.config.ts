import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // DevDock 管理界面前端端口（独立于子服务端口范围 3001-3100）
    // 8080 端口保留给 Nginx 统一入口使用
    port: 3000,
    host: '0.0.0.0',
    proxy: {
      '/api': {
        target: 'http://localhost:8081',
        changeOrigin: true,
      },
      // 代理子服务的请求（动态路由）
      // 实际生产中应使用 Nginx 处理
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
  },
})

