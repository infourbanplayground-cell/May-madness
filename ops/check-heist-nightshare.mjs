// Muscat Heist — a NIGHT's posts (brand/heist/heist-night-share.jsx).
//   python3 build-heist-app.py && node ops/check-heist-nightshare.mjs
// The organiser's POSTS and LINE-UP in the inherited night editor must open
// the Heist night share (not Vol.9's canvas cards), and every card must come
// out of the in-app "Share image" at exactly 1080x1920.
// Muscat Heist — the ORGANISER's screens: the inherited Vol.9 UI (?classic)
// and the sheets that open over the Heist screens, after the re-skin.
//   python3 build-heist-app.py && node ops/check-heist-classic.mjs
//   SHOTS go to <scratch>/heist-qa/classic/
// On every screen: no element computes a Vol.9 colour, no Vol.9 artwork is
// drawn (a data: image in a background), every text run clears WCAG AA
// against the ground it actually sits on (composited down the ancestors —
// reading backgroundColor alone hands back a confident 1:1), nothing scrolls
// sideways, and the page throws nothing.
import { chromium } from 'playwright';
import fs from 'fs';
import http from 'http';
import path from 'path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SC = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const SEASON = JSON.parse(fs.readFileSync(path.join(ROOT, 'heist-season.json'), 'utf8'));
const NAT = JSON.parse(fs.readFileSync(path.join(SC, 'roster', 'state-3011.json'), 'utf8')).state;
const PHOTOS = fs.readFileSync(path.join(SC, 'roster', 'photos-3011.json'), 'utf8');
const APP = process.env.APP || path.join(ROOT, 'heist-index.html');   // APP=<build> checks another build
const BID = fs.readFileSync(APP + '.version', 'utf8').trim();
const OUT = path.join(SC, 'heist-qa', 'classic'); fs.mkdirSync(OUT, { recursive: true });
const st = JSON.parse(JSON.stringify(NAT));
st.sessions.forEach((s, i) => { s.date = SEASON.nights[i]; s.doublePoints = SEASON.doubleNights.includes(s.date); });
const T = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json' };
const map = [['/assets/fonts/brand/', 'brand/fonts/'], ['/assets/fonts/heist/', 'brand/heist/fonts/'], ['/assets/art/', 'brand/heist/art/'],
             ['/assets/up-logo-tight.png', 'brand/heist/up-logo-tight.png'], ['/assets/heist-logo.webp', 'brand/heist/heist-logo.webp'], ['/assets/heist-logo.png', 'brand/heist/heist-logo.png'], ['/assets/history.json', 'brand/national/history.json'],
             ['/assets/', 'brand/national/']];
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const json = o => { r.writeHead(200, { 'Content-Type': 'application/json' }); r.end(typeof o === 'string' ? o : JSON.stringify(o)); };
  if (u === '/' || u === '/index.html') { r.writeHead(200, { 'Content-Type': T['.html'] }); return r.end(fs.readFileSync(APP)); }
  if (u === '/version.txt') { r.writeHead(200); return r.end(BID + '\n'); }
  if (u === '/state') return json({ ok: true, state: st, version: 1 });
  if (u === '/photos') return json(PHOTOS);
  if (u === '/session-photos') return json({ ok: true, photos: {} });
  if (u === '/api/roster') return json({ ok: true, players: [] });
  // the owner's line-up artwork (heist-api /api/lineup): one match carries a picture
  if (u === '/api/lineup') return json({ ok: true, art: { '7/qf1': '/lineup/ep07-qf1.jpg?v=1' } });
  if (u === '/lineup/ep07-qf1.jpg') { r.writeHead(200, { 'Content-Type': 'image/jpeg' }); return r.end(fs.readFileSync(path.join(ROOT, 'brand/heist/art/art-ep09-walkout.jpg'))); }
  if (u === '/save') { q.resume(); return json({ ok: true }); }
  for (const [a, b] of map) if (u.startsWith(a)) {
    const f = path.join(ROOT, b + u.slice(a.length));
    if (fs.existsSync(f) && !fs.statSync(f).isDirectory()) { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'x' }); return r.end(fs.readFileSync(f)); }
  }
  r.writeHead(404); r.end();
}).listen(0);
const ORIGIN = `http://127.0.0.1:${srv.address().port}`;
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const fails = [];

async function open(admin, url) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, ...(process.env.UA === "iphone" ? { userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 26_0_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/158.0 Mobile/15E148 Safari/604.1" } : {}) });
  await ctx.addInitScript(admin => { try {
    localStorage.setItem('mh-once-loaded', 'never');
    localStorage.setItem('aa-me', 'p_mptqpbkf_p7qv5');
    if (admin) { const exp = Math.floor(Date.now() / 1000) + 86400; localStorage.setItem('july-heat-admin', 'admin'); localStorage.setItem('july-heat-token', `admin.${exp}.sig`); }
  } catch (e) {} }, admin);
  const pg = await ctx.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(e.message));
  await pg.route('**/unpkg.com/**', r => {
    const u = r.request().url();
    const f = /html-to-image/.test(u) ? 'h2i.js' : /babel/.test(u) ? 'babel.js' : /react-dom/.test(u) ? 'react-dom.js' : 'react.js';
    r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') });
  });
  // Tailwind's runtime is what lays the inherited screens out — served from
  // the local copy the National harness uses, or there is no layout to check
  const tw = path.join(SC, 'vendor', 'tailwind.js');
  await pg.route('**/cdn.tailwindcss.com/**', r => r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.existsSync(tw) ? fs.readFileSync(tw, 'utf8') : '' }));
  await pg.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
  await pg.goto(ORIGIN + url, { waitUntil: 'load' });
  if (process.env.WHY) await pg.evaluate(() => { window.__why = 1; });
  await pg.waitForTimeout(1800);
  return { ctx, pg, errs };
}


const results = [];
{
  const { ctx, pg, errs } = await open(true, '/?classic');
  // the organiser's POSTS and LINE-UP in the inherited night editor
  await pg.locator('nav button', { hasText: 'SESSIONS' }).first().click(); await pg.waitForTimeout(600);
  await pg.locator('.jh-mock-sess').last().click(); await pg.waitForTimeout(800);
  await pg.locator('button', { hasText: /FULL RESULTS/ }).first().click(); await pg.waitForTimeout(800);
  for (const [chip, want] of [['Posts', 'draw'], ['Line-up', 'lineup']]) {
    const b = pg.locator('button').filter({ hasText: new RegExp('(^|[^A-Za-z])' + chip + '\\W*$', 'i') }).first();
    if (!await b.count()) { results.push(`classic ${chip}: chip not found`); continue; }
    await b.click(); await pg.waitForTimeout(800);
    await pg.waitForSelector('.mh-sharescale .mh-story', { timeout: 15000 }).catch(() => {});
    const h = await pg.evaluate(() => location.hash + ' ' + !!document.querySelector('.mh-sharescale .mh-story'));
    results.push(`classic ${chip} -> ${h}` + (h.includes(`nightshare/${st.sessions.length}/` + want) && h.endsWith('true') ? '  ok' : '  FAIL'));   // the LAST night: the editor opens .jh-mock-sess.last(), and National's live state grew an 8th night
    await pg.goto(ORIGIN + '/?classic'); await pg.waitForTimeout(1500);
    await pg.locator('nav button', { hasText: 'SESSIONS' }).first().click(); await pg.waitForTimeout(600);
    await pg.locator('.jh-mock-sess').last().click(); await pg.waitForTimeout(800);
    await pg.locator('button', { hasText: /FULL RESULTS/ }).first().click(); await pg.waitForTimeout(800);
  }
  await ctx.close();
}
{
  // the same chips from the Heist screens: Organiser opens the inherited
  // editor as an OVERLAY, and on 2 Dec the share opened underneath it, so the
  // buttons looked dead. The editor must close and the share must be on top.
  const N = st.sessions.length;
  for (const [chip, want] of [['Posts', 'draw'], ['Line-up', 'lineup']]) {
    const { ctx, pg } = await open(true, '/#session/' + N);
    await pg.waitForTimeout(1200);
    await pg.locator('button[data-org]').first().click(); await pg.waitForTimeout(1000);
    const full = pg.locator('button', { hasText: /FULL RESULTS/ }).first();
    if (await full.count()) { await full.click(); await pg.waitForTimeout(800); }
    const b = pg.locator('.fixed.inset-0 button').filter({ hasText: new RegExp('(^|[^A-Za-z])' + chip + '\\W*$', 'i') }).first();
    if (!await b.count()) { results.push(`overlay ${chip}: chip not found  FAIL`); await ctx.close(); continue; }
    await b.click(); await pg.waitForTimeout(1200);
    await pg.waitForSelector('.mh-sharescale .mh-story', { timeout: 15000 }).catch(() => {});
    const r = await pg.evaluate(() => { const st = document.querySelector('.mh-sharescale .mh-story'); if (!st) return 'no share';
      const b = st.getBoundingClientRect(); const top = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
      return location.hash + (top && top.closest('.mh-sharescale') ? ' on top' : ' COVERED by ' + (top ? top.tagName + '.' + String(top.className).slice(0, 30) : '?')); });
    results.push(`overlay ${chip} -> ${r}` + (r.includes('nightshare/' + N + '/' + want) && r.endsWith('on top') ? '  ok' : '  FAIL'));
    await ctx.close();
  }
}
{
  // every card exports at exactly 1080x1920 through the in-app button
  const { ctx, pg, errs } = await open(true, '/#nightshare/7/lineup');
  for (const k of ['lineup', 'draw', 'tables', 'bracket', 'champions', 'points']) {
    await pg.evaluate(k => { window.__mhLastExport = null; location.hash = 'nightshare/7/' + k; }, k); await pg.waitForTimeout(1200);
    // the logo is an image, so no text check sees it lying over a name (it did, on the line-up)
    const hits = await pg.evaluate(() => {
      const L = document.querySelector('.mh-story .mn-logo img'); if (!L) return [];
      const a = L.getBoundingClientRect(), out = [], lock = L.closest('.mn-lockup');
      const w = document.createTreeWalker(document.querySelector('.mh-story'), NodeFilter.SHOW_TEXT);
      for (let n; (n = w.nextNode());) {
        if (!n.textContent.trim() || lock.contains(n.parentElement)) continue;
        const rg = document.createRange(); rg.selectNodeContents(n);
        for (const b of rg.getClientRects()) if (Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 3 && Math.min(a.right, b.right) - Math.max(a.left, b.left) > 3) { out.push(n.textContent.trim().slice(0, 24)); break; }
      }
      return out;
    });
    if (hits.length) results.push(`logo over text on ${k}: ${hits.join(' | ')}  FAIL`);
    if (k === 'lineup') {
      // QF1 of night 7 has uploaded artwork: it must be the picture behind the line-up,
      // and the sheet must link to that match's slot on /photos/
      const lu = await pg.evaluate(() => ({ bg: (document.querySelector('.mh-story .mh-nsbg img') || {}).src || '',
        link: (document.querySelector('.mh-luart') || {}).href || '', circles: document.querySelectorAll('.mh-story .mn-avatar').length,
        cards: document.querySelectorAll('.mh-story .mh-tcard').length }));
      results.push(`line-up artwork behind QF1: ${lu.bg.includes('/lineup/ep07-qf1.jpg') ? 'yes' : 'NO (' + lu.bg + ')'}` + (lu.bg.includes('/lineup/ep07-qf1.jpg') ? '  ok' : '  FAIL'));
      results.push(`upload link: ${lu.link.replace(/^https?:\/\/[^/]+/, '')}` + (lu.link.endsWith('/photos/#lineup-7-qf1') ? '  ok' : '  FAIL'));
      results.push(`line-up faces: ${lu.cards} trading cards, ${lu.circles} circles` + (lu.cards === 4 && !lu.circles ? '  ok' : '  FAIL'));
    } else {
      const c = await pg.evaluate(() => document.querySelectorAll('.mh-story .mn-avatar').length);
      if (c) results.push(`${k}: ${c} circle avatars left  FAIL`);
    }
    // text cut by its box, or running out of the card — the wider face did both
    // ("champions" off the edge) and every check above passed
    const cut = await pg.evaluate(() => {
      const F = document.querySelector('.mh-story').getBoundingClientRect(), out = [];
      for (const e of document.querySelectorAll('.mh-story *')) {
        const own = [...e.childNodes].find(n => n.nodeType === 3 && n.textContent.trim()); if (!own || !e.offsetWidth) continue;
        const rg = document.createRange(); rg.selectNodeContents(own); const b = rg.getBoundingClientRect();
        if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'visible') out.push('cut "' + own.textContent.trim().slice(0, 20) + '"');
        else if (b.right > F.right + 1 || b.left < F.left - 1) out.push('off the card "' + own.textContent.trim().slice(0, 20) + '"');
      }
      return out;
    });
    if (cut.length) results.push(`${k}: ${cut.slice(0, 3).join(' | ')}  FAIL`);
    const dl = pg.waitForEvent('download', { timeout: 20000 }).catch(() => null);
    await pg.locator('button', { hasText: 'Share image' }).click();
    const d = await dl; if (d) await d.saveAs(path.join(OUT, 'post-' + k + '.png'));
    const r = await pg.evaluate(async () => { for (let i = 0; i < 40 && !window.__mhLastExport; i++) await new Promise(r => setTimeout(r, 250));
      const b = window.__mhLastExport; if (!b) return null; const im = await createImageBitmap(b); return [im.width, im.height, b.size]; });
    results.push(`export ${k}: ${r ? r.join('x').replace(/x(\d+)$/, ' · $1 bytes') : 'NOTHING'}` + (r && r[0] === 1080 && r[1] === 1920 ? '  ok' : '  FAIL'));
    // the share is two taps now (no download event), so keep the file the button built
    if (r) {
      const b64 = await pg.evaluate(async () => { const a = new Uint8Array(await window.__mhLastExport.arrayBuffer()); let s = ''; for (let i = 0; i < a.length; i += 32768) s += String.fromCharCode(...a.subarray(i, i + 32768)); return btoa(s); });
      fs.mkdirSync(OUT, { recursive: true }); fs.writeFileSync(path.join(OUT, 'post-' + k + '.png'), Buffer.from(b64, 'base64'));
    }
  }
  if (errs.length) results.push('page errors: ' + errs.join(' | '));
  await ctx.close();
}
console.log(results.join('\n'));
await browser.close(); srv.close();
if (results.some(r => /FAIL|NOTHING|errors/.test(r))) process.exit(1);
