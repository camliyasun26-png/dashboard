import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  build: {
    // 直接产出到 Spring Boot 的静态资源目录，打包后一个 jar 即可访问整个大屏
    outDir: '../backend/src/main/resources/static',
    emptyOutDir: true
  },
  server: {
    host: '127.0.0.1',
    port: 5173,
    proxy: {
      // 开发期把 /api 转发到 Spring Boot，避免跨域配置
      '/api': {
        target: 'http://127.0.0.1:8080',
        changeOrigin: true
      }
    }
  }
})
