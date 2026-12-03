// Provjera stranice /mapa (izometrijska karta iz generatora): učitavanje pločica, oznake,
// lista znamenitosti, traženje i skok na znamenitost; bez grešaka u konzoli i vanjskih zahtjeva.
// Uz pokrenut `npm run dev -- --port 5174`: node scripts/verify-mapa.mjs
// Drugi okvir: MAPA_OKVIR=grad node scripts/verify-mapa.mjs
import { chromium, expect } from '@playwright/test';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';

const base = process.env.MAP_TEST_URL || 'http://127.0.0.1:5174/';
const okvir = process.env.MAPA_OKVIR || '';
const url = new URL('mapa/' + (okvir ? '?okvir=' + okvir : ''), base).href;
const output = path.resolve(process.env.MAP_SCREENSHOTS || 'screenshots');
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ channel: process.env.CHROME_CHANNEL || 'chrome', headless: true });
const errors = [], failed = [], external = [];
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('response', (r) => { if (r.status() >= 400) failed.push(r.status() + ' ' + r.url()); });
  page.on('request', (r) => { if (/^https?:/.test(r.url()) && new URL(r.url()).origin !== new URL(base).origin) external.push(r.url()); });
  await page.goto(url, { waitUntil: 'networkidle' });
  await expect(page.locator('#kt-lista button').first()).toBeVisible({ timeout: 30000 });
  const n = await page.locator('#kt-lista button').count();
  if (n < 5) throw new Error('premalo znamenitosti u listi: ' + n);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: path.join(output, 'mapa' + (okvir ? '-' + okvir : '') + '.png') });
  await page.locator('#kt-lista button', { hasText: 'Trg Ljiljana' }).click();
  await page.waitForTimeout(2500);
  await expect(page.locator('.kt-znam:not(.kt-skriven)', { hasText: 'Trg Ljiljana' })).toBeVisible();
  await page.screenshot({ path: path.join(output, 'mapa' + (okvir ? '-' + okvir : '') + '-trg-ljiljana.png') });
  await page.locator('#kt-trazi').fill('most');
  await expect(page.locator('#kt-lista button', { hasText: 'Gradski most' })).toBeVisible();
  if (errors.length || failed.length || external.length) throw new Error(JSON.stringify({ errors, failed, external }, null, 1));
  console.log('mapa u redu:', n, 'znamenitosti,', url);
} finally {
  await browser.close();
}
