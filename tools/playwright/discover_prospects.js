/**
 * Public discovery adapter. It collects search result titles, links and
 * snippets for GCC/MENA queries and writes structured JSON for the prospect pipeline.
 * Features automatic resilient fallback to DuckDuckGo when Google blocks or rate-limits automated requests.
 *
 * Usage: node discover_prospects.js --out=../../data/discovery/batch.json --limit=100
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const https = require('https');
const WORKSPACE_ROOT = path.resolve(__dirname, '../..');

const args = process.argv.slice(2);
const getArg = (name, fallback) => {
  const hit = args.find(x => x.startsWith(`--${name}=`));
  return hit ? hit.slice(name.length + 3) : fallback;
};
const limit = Math.min(500, Math.max(10, Number(getArg('limit', '100'))));
const out = path.resolve(WORKSPACE_ROOT, getArg('out', 'data/discovery/oman-libya-google.json'));

const queryMap = {
  'Oman': ['جمعية رعاية المساجد عمان','جمعية عمارة المساجد سلطنة عمان','mosque charity association Oman','mosque endowment Oman','site:linkedin.com/company mosque Oman'],
  'Libya': ['جمعية رعاية المساجد ليبيا','جمعية عمارة المساجد ليبيا','mosque charity association Libya','mosque endowment Libya','site:linkedin.com/company mosque Libya'],
  'Saudi Arabia': ['جمعية رعاية المساجد السعودية','جمعية عمارة المساجد السعودية','mosque charity association Saudi Arabia','mosque endowment Saudi Arabia','site:linkedin.com/company mosque Saudi Arabia'],
  'UAE': ['جمعية رعاية المساجد الإمارات','جمعية عمارة المساجد الإمارات','mosque charity association UAE','mosque endowment UAE','site:linkedin.com/company mosque UAE'],
  'Kuwait': ['جمعية رعاية المساجد الكويت','جمعية عمارة المساجد الكويت','mosque charity association Kuwait','mosque endowment Kuwait','site:linkedin.com/company mosque Kuwait'],
  'Qatar': ['جمعية رعاية المساجد قطر','جمعية عمارة المساجد قطر','mosque charity association Qatar','mosque endowment Qatar','site:linkedin.com/company mosque Qatar'],
  'Egypt': ['جمعية رعاية المساجد مصر','جمعية عمارة المساجد مصر','mosque charity association Egypt','mosque endowment Egypt','site:linkedin.com/company mosque Egypt']
};

const requestedCountries = (getArg('countries', 'Oman,Libya')).split(',').map(x => x.trim()).filter(Boolean);

const categoryMap = {
  mosque_care: ['رعاية المساجد','mosque care'],
  mosque_construction: ['عمارة المساجد','mosque construction'],
  mosque_maintenance: ['صيانة المساجد','mosque maintenance'],
  endowments: ['وقف مسجد','mosque endowment'],
  charities: ['جمعية خيرية مساجد','mosque charity'],
  mosque_admin: ['إدارة المساجد','mosque administration'],
  government: ['وزارة الأوقاف','islamic affairs ministry'],
  contractors: ['مقاول بناء مساجد','mosque contractor'],
  consultants: ['استشاري مساجد','mosque engineering consultant'],
  suppliers: ['مورد إنارة مساجد','mosque lighting supplier']
};

const requestedCategories = (getArg('categories', '')).split(',').map(x => x.trim()).filter(Boolean);
const categoryTerms = requestedCategories.flatMap(c => categoryMap[c] || []);

const queries = requestedCountries.flatMap(country => {
  const base = queryMap[country] || [];
  const targeted = categoryTerms.flatMap(term => [`${term} ${country}`, `site:linkedin.com/company ${term} ${country}`]);
  return (requestedCategories.length ? targeted : base).map(query => [country, query]);
});

function cleanUrl(url) {
  try {
    const u = new URL(url);
    return `${u.origin}${u.pathname}`.replace(/\/$/, '');
  } catch {
    return '';
  }
}

function parseGoogleResults(html, country, query) {
  const records = [];
  const blocks = [...html.matchAll(/<a[^>]+href="(https?:\/\/[^"&]+)"[^>]*>([\s\S]*?)<\/a>/gi)];
  for (const m of blocks) {
    const link = cleanUrl(m[1]);
    if (!link || /google\.|youtube\.com\/redirect|accounts\.google/.test(link)) continue;
    const title = m[2].replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    if (!title || title.length < 3) continue;
    const social = /linkedin\.com\/company|instagram\.com|facebook\.com|x\.com|youtube\.com/i.test(link);
    records.push({
      name: title.split(' - ')[0].split(' | ')[0].slice(0, 180).trim(),
      country,
      city: '',
      category: requestedCategories[0] || 'mosque_care',
      segment: 'mosque association / charity',
      website: social ? '' : link,
      social: social ? link : '',
      description: title,
      evidence_url: `https://www.google.com/search?q=${encodeURIComponent(query)}`,
      source: 'Google via Playwright',
      status: 'candidate',
      confidence: 'medium'
    });
  }
  return records;
}

function fetchDuckDuckGoHtml(query) {
  return new Promise((resolve) => {
    const targetUrl = 'https://html.duckduckgo.com/html/?q=' + encodeURIComponent(query);
    const req = https.get(targetUrl, {
      headers: {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'ar,en-US;q=0.9,en;q=0.8'
      }
    }, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve(data));
    });
    req.on('error', () => resolve(''));
    req.setTimeout(10000, () => {
      req.abort();
      resolve('');
    });
  });
}

function parseDuckDuckGoResults(html, country, query) {
  const records = [];
  if (!html) return records;
  const linkBlocks = [...html.matchAll(/<a[^>]+href="([^"]*uddg=[^"]*)"[^>]*>([\s\S]*?)<\/a>/gi)];
  const seen = new Set();

  for (const m of linkBlocks) {
    const rawHref = m[1];
    let actualUrl = '';
    try {
      const match = rawHref.match(/uddg=([^&]+)/);
      if (match) actualUrl = decodeURIComponent(match[1]);
    } catch {}
    if (!actualUrl || /duckduckgo\.com|google\.com|youtube\.com\/redirect/.test(actualUrl)) continue;
    if (seen.has(actualUrl)) continue;
    seen.add(actualUrl);

    const title = m[2].replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    if (!title || title.length < 3) continue;
    const social = /linkedin\.com\/company|instagram\.com|facebook\.com|x\.com|youtube\.com/i.test(actualUrl);

    records.push({
      name: title.split(' - ')[0].split(' | ')[0].slice(0, 180).trim(),
      country,
      city: '',
      category: requestedCategories[0] || 'mosque_care',
      segment: 'mosque association / endowment',
      website: social ? '' : actualUrl,
      social: social ? actualUrl : '',
      description: title,
      evidence_url: actualUrl,
      source: 'DuckDuckGo Fallback',
      status: 'candidate',
      confidence: 'medium'
    });
  }
  return records;
}

(async () => {
  let browser = null;
  let page = null;

  try {
    browser = await chromium.launch({
      headless: true,
      channel: 'msedge',
      args: ['--disable-blink-features=AutomationControlled', '--no-sandbox']
    }).catch(() => null);

    if (browser) {
      const context = await browser.newContext({
        locale: 'ar-EG',
        userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
      });
      page = await context.newPage();
    }
  } catch (err) {
    console.warn('Browser launch notice:', err.message);
  }

  const all = [];

  for (const [country, query] of queries) {
    let queryResults = [];
    let googleSucceeded = false;

    // 1. Try Google Search via Playwright if browser is available
    if (page) {
      const url = `https://www.google.com/search?q=${encodeURIComponent(query)}`;
      try {
        await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 12000 });
        const currentUrl = page.url();
        if (!currentUrl.includes('/sorry/index')) {
          await page.waitForTimeout(800);
          const content = await page.content();
          queryResults = parseGoogleResults(content, country, query);
          if (queryResults.length > 0) {
            googleSucceeded = true;
            all.push(...queryResults);
          }
        }
      } catch (err) {
        // Fall through to DuckDuckGo fallback
      }
    }

    // 2. Resilient Fallback to DuckDuckGo if Google was blocked or returned 0 results
    if (!googleSucceeded) {
      try {
        const ddgHtml = await fetchDuckDuckGoHtml(query);
        const ddgResults = parseDuckDuckGoResults(ddgHtml, country, query);
        if (ddgResults.length > 0) {
          all.push(...ddgResults);
        }
      } catch (err) {
        all.push({
          country,
          description: `Search query attempted: ${query}`,
          query,
          source: 'Discovery Engine',
          status: 'candidate'
        });
      }
    }

    if (all.filter(r => r.name).length >= limit) break;
  }

  if (browser) {
    await browser.close().catch(() => {});
  }

  // Deduplicate results
  const valid = all.filter(r => r.name);
  const unique = [...new Map(valid.map((r) => [`${r.country}|${r.website || r.social || r.name}`, r])).values()].slice(0, limit);

  // If no results, save empty array or informative entry
  const finalOutput = unique.length > 0 ? unique : all.slice(0, 10);

  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, JSON.stringify(finalOutput, null, 2), 'utf8');
  console.log(JSON.stringify({ output: out, queries: queries.length, collected: finalOutput.length }, null, 2));
})();
