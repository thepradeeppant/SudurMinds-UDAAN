import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwind from '@tailwindcss/vite'

export default defineConfig(({ mode }) => {
  const { FLASK_RUN_PORT = '5000' } = loadEnv(mode, '..', 'FLASK_RUN_PORT')
  const port = mode === 'e2e' ? 5011 : FLASK_RUN_PORT
  return {
    plugins: [react(), tailwind()],
    envDir: '..',
    server: {
      host: '127.0.0.1',
      strictPort: true,
      // Preserve the browser host so Flask can check the request origin.
      proxy: { '/api': { target: 'http://127.0.0.1:' + port, changeOrigin: false } },
    },
    test: { environment: 'jsdom', include: ['src/**/*.test.jsx'] },
  }
})
