import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './tests',
  workers: 1,
  expect: { timeout: 10000 },
  use: { baseURL: 'http://127.0.0.1:5174', browserName: 'chromium', actionTimeout: 10000 },
  webServer: {
    command: 'npm run dev -- --mode e2e --port 5174',
    url: 'http://127.0.0.1:5174',
    reuseExistingServer: false,
    env: { VITE_API_BASE_URL: '/api' },
  },
})
