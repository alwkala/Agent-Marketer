/**
 * Workspace Playwright Automated Browser Runner
 * Captures high-resolution snapshots, audits UI, and runs visual regressions
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

async function captureDataCon(baseUrl, outDir) {
    console.log(`[Playwright] Starting DataCon+ Snapshot Pipeline against ${baseUrl}...`);
    if (!fs.existsSync(outDir)) {
        fs.mkdirSync(outDir, { recursive: true });
    }

    const browser = await chromium.launch({
        channel: 'msedge',
        headless: true
    });

    const context = await browser.newContext({
        viewport: { width: 1440, height: 900 }
    });

    const page = await context.newPage();

    // 1. Login Page
    const loginUrl = `${baseUrl.replace(/\/$/, '')}/login`;
    console.log(`  -> 1. Capturing Login: ${loginUrl}`);
    await page.goto(loginUrl);
    await page.waitForTimeout(1000);
    await page.screenshot({ path: path.join(outDir, 'login-screen.png') });

    // 2. Authentication
    console.log('  -> 2. Authenticating...');
    await page.fill('input[name="username"]', 'admin');
    await page.fill('input[name="password"]', 'admin123');
    await Promise.all([
        page.waitForNavigation({ waitUntil: 'load' }).catch(() => {}),
        page.click('button[type="submit"]')
    ]);
    await page.waitForTimeout(2000);

    // 3. Dashboard (Dark Mode)
    console.log('  -> 3. Capturing Dashboard (Dark Mode)...');
    await page.screenshot({ path: path.join(outDir, 'dashboard-dark.png') });

    // 4. Dashboard (Light Mode)
    console.log('  -> 4. Capturing Dashboard (Light Mode)...');
    await page.evaluate(() => {
        document.documentElement.classList.remove('dark');
        localStorage.setItem('datacon_theme', 'light');
    });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: path.join(outDir, 'dashboard-light.png') });

    // Revert to dark
    await page.evaluate(() => {
        document.documentElement.classList.add('dark');
        localStorage.setItem('datacon_theme', 'dark');
    });
    await page.waitForTimeout(500);

    // 5. WHM Modal
    console.log('  -> 5. Capturing WHM Console Modal...');
    await page.evaluate(() => {
        const btn = document.querySelector('button[title*="WHM"], button[title*="خدمات"]');
        if (btn) btn.click();
    });
    await page.waitForTimeout(1200);
    await page.screenshot({ path: path.join(outDir, 'whm-modal.png') });
    await page.keyboard.press('Escape');
    await page.waitForTimeout(600);

    // 6. Glances Modal
    console.log('  -> 6. Capturing Glances Screen Modal...');
    await page.evaluate(() => {
        const btn = document.querySelector('button[title*="Glances"], button[title*="شاشة"]');
        if (btn) btn.click();
    });
    await page.waitForTimeout(2000);
    await page.screenshot({ path: path.join(outDir, 'glances-modal.png') });
    await page.keyboard.press('Escape');
    await page.waitForTimeout(600);

    // 7. NOC Wall
    const nocUrl = `${baseUrl.replace(/\/$/, '')}/noc`;
    console.log(`  -> 7. Capturing NOC Wall: ${nocUrl}`);
    await page.goto(nocUrl);
    await page.waitForTimeout(3500);
    await page.screenshot({ path: path.join(outDir, 'noc-wall.png') });

    // 8. Documentation Portal
    const docsUrl = `${baseUrl.replace(/\/$/, '')}/docs/`;
    console.log(`  -> 8. Capturing Docs Portal: ${docsUrl}`);
    await page.goto(docsUrl);
    await page.waitForTimeout(2000);
    await page.screenshot({ path: path.join(outDir, 'docs-portal.png') });

    await browser.close();
    console.log(`[Playwright] All snapshots successfully stored in ${outDir}`);
}

async function captureGeneric(targetUrl, outPath, width = 1440, height = 900) {
    console.log(`[Playwright] Capturing ${targetUrl} -> ${outPath}...`);
    const outDir = path.dirname(outPath);
    if (!fs.existsSync(outDir)) {
        fs.mkdirSync(outDir, { recursive: true });
    }

    const browser = await chromium.launch({
        channel: 'msedge',
        headless: true
    });

    const page = await browser.newPage({
        viewport: { width: parseInt(width), height: parseInt(height) }
    });

    await page.goto(targetUrl, { waitUntil: 'networkidle' });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: outPath, fullPage: true });

    await browser.close();
    console.log(`[Playwright] Snapshot saved to ${outPath}`);
}

// Parse CLI arguments
const args = process.argv.slice(2);
const appArg = args.find(a => a.startsWith('--app='))?.split('=')[1] || (args.includes('--datacon') ? 'datacon' : null);
const urlArg = args.find(a => a.startsWith('--url='))?.split('=')[1] || 'http://localhost/admin-agent/datacon/';
const outArg = args.find(a => a.startsWith('--out='))?.split('=')[1] || path.join(__dirname, '..', '..', 'datacon', 'docs', 'assets', 'screenshots');

if (appArg === 'datacon' || args.length === 0) {
    captureDataCon(urlArg, outArg).catch(err => {
        console.error('[Playwright Error]:', err);
        process.exit(1);
    });
} else {
    const singleOut = args.find(a => a.startsWith('--file='))?.split('=')[1] || path.join(outArg, 'snapshot.png');
    captureGeneric(urlArg, singleOut).catch(err => {
        console.error('[Playwright Error]:', err);
        process.exit(1);
    });
}
