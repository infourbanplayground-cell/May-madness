// HEADLINERS: the flat brand files (mark, icons, link preview, no-photo card).
//   node ops/render-headliners-brand.mjs
import { chromium } from 'playwright';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
const D = 'brand/headliners', M = JSON.parse(fs.readFileSync(`${D}/mark.json`)), S = JSON.parse(fs.readFileSync('headliners-season.json'));
const pool = S.voucher * 2 * S.nights.length + S.seasonPrizes.reduce((a, b) => a + b, 0);
const font = fs.readFileSync(`${D}/fonts/Anton-latin.woff2`).toString('base64'), fg = fs.readFileSync(`${D}/fonts/FamiljenGrotesk-latin.woff2`).toString('base64');
// the logo (31 Dec): letters, the ball on the i, the club's line
const mark = (w, c, seam = '#FF4A14') => `<svg viewBox="0 0 ${M.w} ${M.club.h}" width="${w}" fill="${c}" style="display:block">${M.letters.map(l => `<path d="${l.d}"/>`).join('')}<circle cx="${M.ball.x}" cy="${M.ball.y}" r="${M.ball.r}" fill="#CDF32A"/><path d="${M.ball.seam}" fill="none" stroke="${seam}" stroke-width="${M.ball.r * .15}" stroke-linecap="round"/><path d="${M.club.d}"/></svg>`;
const bars = s => `<svg viewBox="0 0 100 100" width="${s}" height="${s}" style="display:block"><rect width="100" height="100" fill="#FF4A14"/>${[.45, .8, 1, .62, .88].map((h, i) => `<rect x="${17 + i * 14}" y="${78 - 56 * h}" width="10" height="${56 * h}" fill="#0B0B0C"/>`).join('')}</svg>`;
const art = fs.readFileSync(`${D}/art/art-t1.jpg`).toString('base64');
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const shot = async (html, w, h, out, o = {}) => { const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.setContent(`<style>@font-face{font-family:A;src:url(data:font/woff2;base64,${font})}@font-face{font-family:F;font-weight:400 700;src:url(data:font/woff2;base64,${fg})}*{margin:0;box-sizing:border-box}body{width:${w}px;height:${h}px;overflow:hidden;font-family:F}</style>${html}`);
  const bad = await p.evaluate(async () => { await Promise.all([document.fonts.load('40px A'), document.fonts.load('600 20px F')]); await document.fonts.ready; return [...document.fonts].some(f => f.status !== 'loaded'); });
  if (bad) throw new Error('a face did not load: ' + out);
  await p.screenshot({ path: out, ...o }); await p.close(); };
await shot(mark(1240, '#0B0B0C', '#0B0B0C'), 1240, 501, '/tmp/hl-logo.png', { omitBackground: true });
const band = fs.readFileSync(`${D}/art/band-photo.jpg`).toString('base64');   // the players as the band: the owner's own picture (the one-ink version is art/band.png)
await shot(`<div style="background:#0B0B0C;height:630px;position:relative;overflow:hidden"><img src="data:image/jpeg;base64,${band}" style="position:absolute;inset:0;width:1200px;height:630px;object-fit:cover"><div style="position:absolute;left:44px;top:34px">${mark(440, '#FFF1DC', '#0B0B0C')}</div><div style="position:absolute;left:640px;top:36px;font:700 33px/1.3 F;color:#FFF1DC">Ten nights. Ten sounds.<br>Mon and Wed from 4 January<br>${S.venue}. ${pool} OMR prize pool</div></div>`, 1200, 630, `${D}/og-card.jpg`, { type: 'jpeg', quality: 90 });
await shot(`<div style="background:#FF4A14;height:1350px;display:grid;place-items:center;font:1050px/1 A;color:#0B0B0C;padding-bottom:180px">?</div>`, 1080, 1350, `${D}/noface.jpg`, { type: 'jpeg', quality: 86 });
for (const [f, s] of [['favicon-64', 64], ['apple-touch-icon', 180], ['icon-192', 192], ['icon-512', 512], ['icon-maskable-512', 512]]) await shot(bars(s), s, s, `${D}/${f}.png`);
fs.mkdirSync(`${D}/logo`, { recursive: true });
for (const [n, c, sm] of [['for-orange', '#0B0B0C', '#FF4A14'], ['for-white', '#0B0B0C', '#FFFFFF'], ['for-black', '#FFF1DC', '#0B0B0C']]) { fs.writeFileSync(`${D}/logo/headliners-logo-${n}.svg`, mark(3146, c, sm).replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ')); await shot(mark(3146, c, sm), 3146, 1270, `${D}/logo/headliners-logo-${n}.png`, { omitBackground: true }); }
await b.close();
execFileSync('python3.13', ['-c', `from PIL import Image;Image.open('/tmp/hl-logo.png').save('${D}/logo.webp',quality=92)`]);
fs.writeFileSync(`${D}/manifest.webmanifest`, JSON.stringify({ name: 'HEADLINERS', short_name: 'HEADLINERS', start_url: '/', display: 'standalone', background_color: '#FF4A14', theme_color: '#FF4A14',
  icons: [['192', 'any'], ['512', 'any']].map(([s, p]) => ({ src: `/icon-${s}.png`, sizes: `${s}x${s}`, type: 'image/png', purpose: p })).concat({ src: '/icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' }) }, null, 1));
console.log('brand files ok, link preview', (fs.statSync(`${D}/og-card.jpg`).size / 1024).toFixed(0) + 'KB');
