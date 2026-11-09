# Workspace Playwright Browser Testing & Visual QA Suite

> **Permanent browser automation, full-page screenshot capture, and visual regression toolset integrated into Admin-Agent.**

---

## 🚀 Capabilities

1. **Multi-Server Visual Regression QA Matrix (`visual_matrix_runner.js`):**
   - Automatically audits cPanel login portals (**WHM `:2087`**, **Webmail `:2096`**, **cPanel `:2083`**) across color modes (**Light / Dark**), languages (**Arabic RTL / English LTR**), and viewports (**Desktop 1440x900 / Mobile 390x844**).
   - Enforces the **One-Page Fold Invariant (`RULE-UI-001`)**: asserts `document.documentElement.scrollHeight <= window.innerHeight`.
   - Enforces **DOM Architecture Integrity (`RULE-OPS-015`)**: verifies presence of `id="content-container"` on `<main>` and `id="login-container"` on the authentication card.
   - Enforces **Provider Attribution Persistence**: verifies `Powered by Alwkala Digital Agency` linking to `https://alwkala.com`.
   - Generates comprehensive markdown audit report (`QA_AUDIT_REPORT.md`) with pass/fail metrics.

2. **Playwright Test Runner (`tests/visual-regression.spec.js`):**
   - Full integration with `@playwright/test` for CI/CD test automation and HTML report generation.

3. **DataCon+ Real-Time NOC Telemetry Captures (`runner.js`):**
   - Captures multi-state views (Login, Dark Mode Dashboard, Light Mode Dashboard, WHM Modal, Glances Modal, NOC Wall).

---

## 🛠️ Usage Commands

### 1. Visual QA Matrix Runner (Turnkey)

Run comprehensive visual QA against Server `eme` or Server `g5`:

```bash
# Full Matrix on Server eme (12 scenarios across WHM, Webmail, cPanel)
node tools/playwright/visual_matrix_runner.js --server=eme

# Full Matrix on Server g5 (Alwkala)
node tools/playwright/visual_matrix_runner.js --server=g5

# Filter by specific service, locale, or theme
node tools/playwright/visual_matrix_runner.js --server=eme --service=whm --theme=dark --locale=ar

# Run in headed mode to inspect the browser visually
node tools/playwright/visual_matrix_runner.js --server=eme --headed
```

Or via npm:
```bash
cd tools/playwright
npm run visual-qa:eme
npm run visual-qa:g5
```

### 2. Playwright Test Suite (with HTML Report)

```bash
cd tools/playwright
npx playwright test

# Open interactive HTML report
npx playwright show-report ../../artifacts/visual-qa/report
```

### 3. DataCon+ Telemetry Snapshot Pipeline

```bash
# Via Node Runner
node tools/playwright/runner.js --app=datacon

# Via Python Wrapper
python scripts/capture_ui_snapshots.py --app datacon
```

---

## 📁 Output Artifacts

- **Visual QA Snapshots & Reports**:
  `artifacts/visual-qa/<server_id>/`
  - Snapshots: `<service>_<locale>_<theme>_<viewport>.png`
  - Audit Report: `artifacts/visual-qa/<server_id>/QA_AUDIT_REPORT.md`
- **DataCon+ Telemetry Snapshots**:
  `datacon/docs/assets/screenshots/`
