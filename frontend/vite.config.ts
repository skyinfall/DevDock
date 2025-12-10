import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// 从环境变量读取允许的主机名列表
const allowedHosts = process.env.VITE_ALLOWED_HOSTS
  ? process.env.VITE_ALLOWED_HOSTS.split(',')
  : ['localhost', '127.0.0.1']

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // DevDock 管理界面前端端口（独立于子服务端口范围 3001-3100）
    port: 3000,
    host: '0.0.0.0',
    // 允许访问的主机名（用于安全检查）
    allowedHosts,
    proxy: {
      '/api': {
        target: 'http://localhost:18081',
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

