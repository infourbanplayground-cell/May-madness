// HEADLINERS round profile pictures (WhatsApp group, Instagram) and how they look tiny: node ops/headliners-profile.mjs <preview.png>
import { chromium } from 'playwright'; import fs from 'node:fs';
const D = 'brand/headliners', M = JSON.parse(fs.readFileSync(`${D}/mark.json`)), up = 'data:image/png;base64,' + fs.readFileSync('brand/national/up-logo-national.png').toString('base64'), K = '#0B0B0C', Q = '#FF4A14';
const ball = `<circle cx="${M.ball.x}" cy="${M.ball.y}" r="${M.ball.r}" fill="#CDF32A"/><path d="${M.ball.seam}" fill="none" stroke="${Q}" stroke-width="11"/>`, L = (a, b) => M.letters.slice(a, b).map(l => `<path d="${l.d}"/>`).join('');
const w1 = 1340 - 27, w2 = 3119 - 1390, k = w2 / w1, h = 1000 * k + 95 + 1000;
const stack = `<svg viewBox="0 0 ${w2} ${h + 330}" style="height:790px;display:block" fill="${K}"><g transform="scale(${k}) translate(-27 0)">${L(0, 4)}</g><g transform="translate(-1390 ${1000 * k + 95})">${L(4, 10)}${ball}</g><g transform="translate(0 ${h + 75}) scale(${w2 / 3092}) translate(-27 -1082)"><path d="${M.club.d}"/></g></svg>`;
const wide = `<svg viewBox="0 0 ${M.w} ${M.club.h}" style="width:850px;display:block" fill="${K}">${L(0, 10)}${ball}<path d="${M.club.d}"/></svg>`;
const club = `<div style="width:510px;height:795px;background:${K};-webkit-mask:url(${up}) center/contain no-repeat"></div>`;
const page = x => `<div style="width:1080px;height:1080px;background:${Q};display:grid;place-items:center">${x}</div>`;
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), p = await b.newPage({ viewport: { width: 1080, height: 1080 } }); fs.mkdirSync(`${D}/logo/profile`, { recursive: true });
const P = {}; for (const [n, x] of [['whatsapp-group', stack], ['wide', wide], ['instagram-profile', club]]) { await p.setContent(`<style>*{margin:0}</style>${page(x)}`); await p.waitForTimeout(150); P[n] = await p.screenshot(n === 'wide' ? {} : { path: `${D}/logo/profile/${n}.png` }); }
await p.setViewportSize({ width: 1300, height: 560 });
await p.setContent(`<style>*{margin:0}body{background:#fff;display:flex;gap:40px;padding:30px}img{border-radius:50%;display:block}</style>` + Object.values(P).map(i => { const s = 'data:image/png;base64,' + i.toString('base64'); return `<div><img src="${s}" width="370"><div style="display:flex;gap:24px;align-items:center;margin-top:20px"><img src="${s}" width="96"><img src="${s}" width="50"><img src="${s}" width="32"></div></div>`; }).join('')); await p.waitForTimeout(200); await p.screenshot({ path: process.argv[2] }); await b.close();
