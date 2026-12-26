#!/usr/bin/env node
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch { pw = require(path.join(process.env.HOME, 'node_modules', 'playwright')); }
const args = process.argv.slice(2);
const urls = args.filter((a, i) => !a.startsWith('--') && args[i - 1] !== '--out');
const i = args.indexOf('--out');
const out = i >= 0 ? args[i + 1] : null;
if (!urls.length || !out) { console.error('usage: node look.mjs <url> [url ...] --out <folder>'); process.exit(2); }
fs.mkdirSync(out, { recursive: true });
const screens = { desktop: { viewport: { width: 1440, height: 900 } }, phone: { ...pw.devices['iPhone 14'], defaultBrowserType: undefined } };
const browser = await pw.chromium.launch();
let problems = 0;
for (const [n, url] of urls.entries()) for (const [name, options] of Object.entries(screens)) {
  const ctx = await browser.newContext(options);
  const page = await ctx.newPage();
  const errors = new Set();
  page.on('pageerror', e => errors.add('JS error: ' + e.message.split('\n')[0]));
  page.on('console', m => m.type() === 'error' && errors.add('console: ' + m.text().slice(0, 200)));
  page.on('requestfailed', r => errors.add(`did not load: ${r.url().slice(0, 150)} (${r.failure()?.errorText})`));
  page.on('response', r => r.status() >= 400 && errors.add(`HTTP ${r.status()}: ${r.url().slice(0, 150)}`));
  let info = {};
  try {
    await page.goto(url, { waitUntil: 'load', timeout: 30000 });
    await page.waitForLoadState('networkidle', { timeout: 5000 }).catch(() => {});
    info = await page.evaluate(() => ({
      title: document.title,
      letters: document.body.innerText.trim().length,
      overflow: document.documentElement.scrollWidth - innerWidth,
      images: [...document.images].filter(x => x.complete && !x.naturalWidth).map(x => x.src.slice(0, 150)),
    }));
    if (!info.letters) errors.add('page has no text');
    if (info.overflow > 1) errors.add(`scrolls sideways (${info.overflow}px)`);
    info.images.forEach(x => errors.add('broken image: ' + x));
  } catch (e) { errors.add('did not open: ' + e.message.split('\n')[0]); }
  const file = path.resolve(out, `${n + 1}-${name}.png`);
  await page.screenshot({ path: file }).catch(() => {});
  console.log(`${errors.size ? 'PROBLEM' : 'ok'} ${name} ${url} "${info.title ?? ''}" ${file}`);
  errors.forEach(e => console.log('  - ' + e));
  problems += errors.size;
  await ctx.close();
}
await browser.close();
process.exit(problems ? 1 : 0);
