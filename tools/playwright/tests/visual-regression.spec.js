const { test, expect } = require('@playwright/test');
const fs = require('fs');
const path = require('path');

// Resolve target server configuration
const serversConfigPath = path.resolve(__dirname, '../../../configs/servers.json');
let targetHost = process.env.TARGET_HOST || '185.177.116.247'; // Default: server eme
let targetServerId = process.env.TARGET_SERVER || 'eme';

if (fs.existsSync(serversConfigPath)) {
  try {
    const serversData = JSON.parse(fs.readFileSync(serversConfigPath, 'utf-8'));
    const sId = process.env.TARGET_SERVER || serversData.active_server || 'eme';
    const sInfo = serversData.servers?.[sId];
    if (sInfo && sInfo.host) {
      targetHost = sInfo.host;
      targetServerId = sId;
    }
  } catch (e) {
    // Fall back to default
  }
}

const SERVICES = [
  { name: 'WHM', port: 2087, titleSlug: 'WHM' },
  { name: 'Webmail', port: 2096, titleSlug: 'Webmail' },
  { name: 'cPanel', port: 2083, titleSlug: 'cPanel' },
];

const LOCALES = [
  { code: 'ar', dir: 'rtl', label: 'Arabic' },
  { code: 'en', dir: 'ltr', label: 'English' },
];

const THEMES = ['light', 'dark'];

test.describe(`Visual Regression QA Matrix - Server [${targetServerId}] (${targetHost})`, () => {
  for (const service of SERVICES) {
    for (const locale of LOCALES) {
      for (const theme of THEMES) {
        test(`${service.name} | ${locale.label} (${locale.dir.toUpperCase()}) | ${theme.toUpperCase()} Mode`, async ({ page }, testInfo) => {
          const serviceUrl = `https://${targetHost}:${service.port}/?locale=${locale.code}`;
          
          // Navigate to target service portal
          const response = await page.goto(serviceUrl, { waitUntil: 'domcontentloaded', timeout: 30000 });
          expect(response?.status()).toBeLessThan(400);

          // Wait for custom login wrapper to render
          await page.waitForSelector('#login-container', { state: 'visible', timeout: 15000 });

          // Apply target color theme
          await page.evaluate((targetTheme) => {
            document.documentElement.setAttribute('data-theme', targetTheme);
            try {
              localStorage.setItem('alwkala_theme', targetTheme);
            } catch (e) {}
          }, theme);

          await page.waitForTimeout(600); // Allow smooth transitions to settle

          // 1. Invariant: DOM Container IDs & Security Structure
          const mainContainer = page.locator('#content-container');
          await expect(mainContainer).toBeVisible();

          const loginCard = page.locator('#login-container');
          await expect(loginCard).toBeVisible();

          // 2. Invariant: Brand Logo & Navigation
          const brandLogo = page.locator('.portal-brand-logo');
          await expect(brandLogo).toBeVisible();

          // 3. Invariant: Provider Attribution in Footer (Powered by Alwkala Digital Agency)
          const footerSig = page.locator('.footer-brand-sig');
          await expect(footerSig).toBeVisible();
          await expect(footerSig).toHaveAttribute('href', 'https://alwkala.com');
          await expect(footerSig).toContainText('Powered by Alwkala Digital Agency');

          // 4. Invariant: BiDi Direction Alignment
          const htmlDir = await page.getAttribute('html', 'dir');
          expect(htmlDir).toBe(locale.dir);

          // 5. Invariant: Desktop One-Page Fold (RULE-UI-001 & RULE-UI-005)
          const isDesktop = testInfo.project.name.startsWith('Desktop');
          if (isDesktop) {
            const foldMetrics = await page.evaluate(() => {
              const docHeight = document.documentElement.scrollHeight;
              const viewHeight = window.innerHeight;
              return {
                docHeight,
                viewHeight,
                overflow: docHeight - viewHeight,
                isFoldClean: docHeight <= viewHeight + 2 // 2px tolerance for fractional sub-pixel rounding
              };
            });

            expect(
              foldMetrics.isFoldClean,
              `Visual Fold Violation: document height (${foldMetrics.docHeight}px) exceeds viewport (${foldMetrics.viewHeight}px) by ${foldMetrics.overflow}px`
            ).toBe(true);
          }

          // 6. Capture Visual Regression Snapshot
          const snapshotDir = path.resolve(__dirname, `../../../artifacts/visual-qa/${targetServerId}`);
          fs.mkdirSync(snapshotDir, { recursive: true });

          const snapshotFilename = `${service.name.toLowerCase()}_${locale.code}_${theme}_${testInfo.project.name}.png`;
          const snapshotPath = path.join(snapshotDir, snapshotFilename);

          await page.screenshot({ path: snapshotPath, fullPage: false });
          testInfo.attach(snapshotFilename, { path: snapshotPath, contentType: 'image/png' });
        });
      }
    }
  }
});
