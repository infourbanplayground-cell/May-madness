// The front door, in a real browser, before it ships.
//   node ops/check-landing.mjs            (SHOTS=1 writes full-page screenshots)
// Serves landing/index.html with its /assets from the repo, the vendored
// fonts in place of Google's (Chromium here does not trust the proxy CA, and a
// font that fails to load is a silent fallback), and a cached SaveMyPlay feed
// (FEED=<json>, default <scratch>/mock/smp.json) so the live clips row renders
// and is checked rather than staying hidden.
// Asserts at 1440, 390 and 360: no sideways scroll, no clipped text, every
// text run AA against what is really behind it, the motif drawn, the
// UPRISING markers intact, the clips row filled, and that reduced motion
// leaves everything visible and still.
import { chromium } from 'playwright';
import fs from 'fs'; import path from 'path'; import http from 'http';
const SC = process.env.SC || '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const FEED = process.env.FEED || path.join(SC, 'mock/smp.json');
const ASSETS = { 'hero-court.webp':'brand/landing', 'hero-court.jpg':'brand/landing', 'headliners-feature.webp':'brand/landing', 'headliners-feature.jpg':'brand/landing',
  'headliners-card.webp':'brand/landing', 'headliners-card.jpg':'brand/landing', 'uprising-lockup.webp':'brand/landing', 'up-mark-cream.png':'brand/landing',
  'savemyplay-logo.png':'brand/landing', 'headliners-logo.webp':'brand/landing' };
const html = fs.readFileSync('landing/index.html', 'utf8');
let fails = 0; const say = (ok, m) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${m}`); if (!ok) fails++; };
for (const t of ['UP:WHEN', 'UP:FACTS', 'UP:CADENCE', 'UP:COURTS']) say(html.includes(`<!--${t}-->`) && html.includes(`<!--/${t}-->`), `marker ${t} present`);
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/') { r.writeHead(200, { 'content-type': 'text/html' }); return r.end(html); }
  const f = u.replace('/assets/', '');
  if (ASSETS[f]) { r.writeHead(200); return r.end(fs.readFileSync(path.join(ASSETS[f], f))); }
  r.writeHead(404); r.end();
}).listen(0);
const base = `http://127.0.0.1:${srv.address().port}/`;
const fontsCss = fs.readFileSync('brand/fonts/fonts.css', 'utf8').replace(/url\(\.\//g, 'url(https://fonts.local/');
const thumbs = fs.readdirSync(path.join(SC, 'mock')).filter(f => /^clip\d\.jpg$/.test(f));
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
for (const [name, w, h, rm] of [['desk', 1440, 900, false], ['phone', 390, 844, false], ['p360', 360, 780, false], ['still', 390, 844, true]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, reducedMotion: rm ? 'reduce' : 'no-preference' });
  const p = await ctx.newPage();
  await p.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: fontsCss }));
  await p.route('https://fonts.local/**', r => r.fulfill({ status: 200, contentType: 'font/woff2', body: fs.readFileSync(path.join('brand/fonts', r.request().url().split('/').pop())) }));
  await p.route('**/api.savemyplay.com/**', r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync(FEED) }));
  let k = 0; await p.route('**/smpw.b-cdn.net/**', r => r.fulfill({ status: 200, contentType: 'image/jpeg', body: fs.readFileSync(path.join(SC, 'mock', thumbs[k++ % thumbs.length])) }));
  await p.goto(base); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(1500);
  // scroll through so every reveal fires, then settle
  const H = await p.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < H; y += h * .6) { await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(120); }
  await p.waitForTimeout(1400); await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(300);
  const r = await p.evaluate(() => {
    const lum = c => { const m = c.match(/[\d.]+/g).map(Number); const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 };
      return [.2126 * f(m[0]) + .7152 * f(m[1]) + .0722 * f(m[2]), m[3] === undefined ? 1 : m[3]] };
    // the colour behind an element: first opaque background up the tree;
    // gradient/image grounds are read from a known sample per section
    const GROUND = { hero: 'rgb(150,64,31)', cam: 'rgb(43,18,8)', club: 'rgb(169,73,43)', live: 'rgb(11,11,11)', up: 'rgb(6,18,26)' };
    const bgOf = el => { for (let e = el; e; e = e.parentElement) {
        const cs = getComputedStyle(e);
        if (e.classList.contains('live')) return lum(GROUND.live)[0];
        if (e.classList.contains('up')) return lum(GROUND.up)[0];
        if (e.classList.contains('hero')) return lum(GROUND.hero)[0];
        const [L, a] = lum(cs.backgroundColor); if (a > .9) return L;
        if (e.classList.contains('cam')) return lum(GROUND.cam)[0];
      } return lum('rgb(251,243,232)')[0] };
    const bad = [];
    for (const el of document.querySelectorAll('body *')) {
      if (el.closest('dialog,svg')) continue;
      const t = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).map(n => n.textContent.trim()).join(' '); if (!t) continue;
      const rc = el.getBoundingClientRect(); if (!rc.width) continue;
      const [L] = lum(getComputedStyle(el).color), bg = bgOf(el), ratio = (Math.max(L, bg) + .05) / (Math.min(L, bg) + .05);
      const fs = parseFloat(getComputedStyle(el).fontSize), big = fs >= 24 || (fs >= 18.66 && +getComputedStyle(el).fontWeight >= 700);
      if (ratio < (big ? 3 : 4.5)) bad.push(`${ratio.toFixed(2)} "${t.slice(0, 30)}"`);
    }
    const cut = [...document.querySelectorAll('h1 span,h2,h3,.btn,.facts b,dd,.ladder li,.pill,.ch .v,.factline,.tag')].filter(e => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > innerWidth + 1).map(e => e.textContent.trim().slice(0, 30));
    const warped = [...document.images].filter(i => i.naturalWidth && i.getBoundingClientRect().width > 4 && getComputedStyle(i).objectFit !== 'cover')
      // offsetWidth/Height, not the bounding box: the hero card is rotated, and a
      // rotated box is wider and taller than the image inside it
      .filter(i => Math.abs((i.offsetWidth / i.offsetHeight) / (i.naturalWidth / i.naturalHeight) - 1) > .04)
      .map(i => i.getAttribute('src').split('/').pop());
    const nowLogo = document.querySelector('.now .logo').getBoundingClientRect(), nowCard = document.querySelector('.now').getBoundingClientRect();
    const logoInCard = nowLogo.top >= nowCard.top - 2 && nowLogo.height < nowCard.height * .45;
    const hidden = [...document.querySelectorAll('.rv')].filter(e => +getComputedStyle(e).opacity < .99).length;
    const ghost = document.querySelector('.hero .ghost svg').getBoundingClientRect();
    return { warped, logoInCard, overflow: document.documentElement.scrollWidth > innerWidth, cut, bad: [...new Set(bad)], hidden,
      clips: document.querySelectorAll('#clips-strip .clip').length, clipsShown: !document.getElementById('clips').hidden,
      ghost: ghost.width > 100, anim: getComputedStyle(document.querySelector('.hero .ghost svg')).animationName,
      font: document.fonts.check("900 40px Archivo") && [...document.fonts].some(f => f.family.includes('Archivo') && f.status === 'loaded') };
  });
  say(!r.warped.length, `${name}: no image stretched off its shape ${r.warped.join(' | ')}`);
  say(r.logoInCard, `${name}: now-playing logo sits inside its card`);
  say(!r.overflow, `${name}: no sideways scroll`);
  say(!r.cut.length, `${name}: nothing clipped ${r.cut.join(' | ')}`);
  say(!r.bad.length, `${name}: text contrast ${r.bad.join(' | ')}`);
  say(r.hidden === 0, `${name}: every section revealed (${r.hidden} still hidden)`);
  say(r.clipsShown && r.clips > 0, `${name}: clips row filled (${r.clips})`);
  say(r.ghost && r.font, `${name}: motif drawn, Archivo loaded`);
  say(rm ? r.anim === 'none' : r.anim === 'drift', `${name}: motif motion ${r.anim}${rm ? ' (reduced motion)' : ''}`);
  if (process.env.SHOTS) await p.screenshot({ path: path.join(SC, `landing-${name}.png`), fullPage: true });
  await ctx.close();
}
await b.close(); srv.close();
console.log(fails ? `\n${fails} FAILED` : '\nfront door: all clear');
process.exit(fails ? 1 : 0);
