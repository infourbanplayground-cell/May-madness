// Renders the HEADLINERS mockups. Usage: node ops/render-headliners.mjs covers|boards [id,id]
// Fails if a face the page names was never loaded, or text on a board runs off its side.
import { chromium } from 'playwright';
import fs from 'node:fs';
const SP = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const [mode, only] = process.argv.slice(2);
const OUT = 'brand/themes-vol11/' + ({ artist: 'headliners/artist', stars: 'headliners/stars', press: 'headliners/press', openroad: 'openroad2', posters: 'nowshowing/posters', cities: 'destinations/cities', ig: 'headliners/instagram', stories: 'headliners/instagram/stories', nsboards: 'nowshowing', dsboards: 'destinations' }[mode] || 'headliners' + (mode === 'covers' ? '/covers' : ''));
const ART = ['covers', 'posters', 'cities', 'artist', 'stars', 'press'].includes(mode);
fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto(`file://${SP}/headliners-${mode}.html`);
await p.evaluate(async () => { await Promise.all([...document.fonts].map(f => f.load())); await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); });
const bad = await p.evaluate(() => {
  const out = [...document.fonts].filter(f => f.status !== 'loaded').map(f => 'font not loaded: ' + f.family);
  for (const bd of document.querySelectorAll('.board')) { const B = bd.getBoundingClientRect();
    for (const el of bd.querySelectorAll('*')) { if (el.closest('[data-bleed]') || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
      const r = document.createRange(); r.selectNodeContents(el);
      for (const q of r.getClientRects()) if (q.left < B.left + 20 || q.right > B.right - 20) { out.push(`${bd.id}: "${el.textContent.trim().slice(0, 40)}" off the side`); break; } } }
  // a story: nothing under Instagram's own chrome
  if (document.querySelector('[id^=story-]')) for (const bd of document.querySelectorAll('.board')) { const B = bd.getBoundingClientRect(); for (const el of bd.querySelectorAll('div,span')) { if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue; const r = document.createRange(); r.selectNodeContents(el); const R = r.getBoundingClientRect(), i = parseFloat(getComputedStyle(el).fontSize) * .2, k = el.closest('.eq') ? 200 : 0, q = { top: R.top + i + k, bottom: R.bottom - i - k }; if (q.top - B.top < 215 || q.bottom - B.top > 1625) out.push(`${bd.id}: "${el.textContent.trim().slice(0, 30)}" under Instagram's buttons (${Math.round(q.top - B.top)} to ${Math.round(q.bottom - B.top)})`); } }
  return out; });
const ids = await p.evaluate(s => [...document.querySelectorAll(s)].map(e => e.id), ART ? '.cv' : '.board');
for (const id of ids) if (!only || only.split(',').includes(id)) await p.locator('#' + id).screenshot({ path: `${OUT}/${id}.${ART ? 'jpg' : 'png'}`, ...(ART ? { type: 'jpeg', quality: 93 } : {}) });
await b.close();
console.log(bad.length ? bad.join('\n') : `${ids.length} ${mode} ok`);
process.exit(bad.length ? 1 : 0);
