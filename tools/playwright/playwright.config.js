const { defineConfig, devices } = require('@playwright/test');
const path = require('path');

/**
 * Playwright Visual Regression Configuration
 * Supports multi-server cPanel login portals and hosting state testing
 */
module.exports = defineConfig({
  testDir: './tests',
  timeout: 45000,
  expect: {
    timeout: 10000,
  },
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [
    ['list'],
    ['html', { outputFolder: '../../artifacts/visual-qa/report', open: 'never' }]
  ],
  use: {
    ignoreHTTPSErrors: true, // Crucial for self-signed cPanel certificates (:2087, :2096, :2083)
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'off',
  },

  projects: [
    {
      name: 'Desktop-1440x900',
      use: {
        viewport: { width: 1440, height: 900 },
        userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 AdminAgent/1.2',
      },
    },
    {
      name: 'Desktop-1280x800',
      use: {
        viewport: { width: 1280, height: 800 },
      },
    },
    {
      name: 'Mobile-390x844',
      use: {
        viewport: { width: 390, height: 844 },
        isMobile: true,
        hasTouch: true,
      },
    },
  ],
});
