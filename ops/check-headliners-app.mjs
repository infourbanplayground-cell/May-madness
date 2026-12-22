// HEADLINERS: the built app, driven in a phone. node ops/check-headliners-app.mjs   (SHOTS=1, ONLY=mid|launch, SCREENS=home,wanted)
// Two lives, from the LIVE states cached in <scratch>/hl/: `launch` is the real
// January state (nobody on a point); `mid` is Heist's played nights moved onto
// the January dates, night 5 in play. On every screen: no page error, no
// sideways scroll, no text cut or off the glass, the faces drawn, contrast AA
// against the composited flat ground (type over a picture is skipped), and NO
// GENRE in anything the browser received. Then the facts: the charts' order is
// the engine's, and a score locked on the phone reaches /save.
import { chromium } from 'playwright';
import fs from 'fs'; import http from 'http'; import path from 'path';
const SC = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad', ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const J = f => JSON.parse(fs.readFileSync(path.join(SC, 'hl', f), 'utf8')), S = JSON.parse(fs.readFileSync(path.join(ROOT, 'headliners-season.json')));
const launch = J('headliners.json').state, mid = J('heist.json').state;
mid.sessions = mid.sessions.slice(0, 5).map((s, i) => ({ ...s, date: S.nights[i], name: `Night ${i + 1}`, doublePoints: false }));
{ const s = mid.sessions[4]; s.completed = false; s.bracket = {}; s.groupMatches.slice(10).forEach(m => { delete m.winner; delete m.score; delete m.lossType; delete m.resultAt; }); }
const SCEN = { launch, mid }, saves = []; let cur = 'mid', tour = process.env.TOUR || '[]';
const T = { '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json' };
const DIRS = [['/assets/fonts/brand/', 'brand/fonts/'], ['/assets/fonts/headliners/', 'brand/headliners/fonts/'], ['/assets/art/', 'brand/headliners/art/'], ['/assets/up-logo-tight.png', 'brand/heist/up-logo-tight.png'], ['/assets/history.json', 'brand/national/history.json'], ['/assets/', 'brand/headliners/'], ['/prints/', 'brand/headliners/prints/'], ['/looks/', 'brand/headliners/looks/']];
const APP = fs.readFileSync(path.join(ROOT, process.env.APP || 'headliners-index.html'));
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), send = (t, b) => { r.writeHead(200, { 'Content-Type': t }); r.end(b); }, json = o => send('application/json', JSON.stringify(o));
  if (u === '/') return send('text/html; charset=utf-8', APP);
  if (u === '/tour.js') return send('application/javascript', `window.HL_TOUR=${tour};`);
  if (u === '/version.txt') return send('text/plain', fs.readFileSync(path.join(ROOT, 'headliners-index.html.version')));
  if (u === '/state') return json({ ok: true, state: SCEN[cur], version: 1 });
  if (u === '/photos') return json(J('photos.json')); if (u === '/session-photos') return json({ ok: true, photos: {} });
  if (u === '/api/roster') return json(J('roster.json')); if (u === '/api/loot' || u === '/api/lineup') return json({ ok: true, art: {} });
  if (u === '/save') { let b = ''; q.on('data', c => b += c); q.on('end', () => { saves.push(JSON.parse(b)); json({ ok: true, version: 2 }); }); return; }
  if (u.startsWith('/players/')) { const f = path.join(SC, 'portraits', path.basename(u)); if (fs.existsSync(f)) return send('image/jpeg', fs.readFileSync(f)); }
  for (const [a, b] of DIRS) if (u.startsWith(a)) { const f = path.join(ROOT, b + u.slice(a.length)); if (fs.existsSync(f) && fs.statSync(f).isFile()) return send(T[path.extname(f)] || 'x', fs.readFileSync(f)); }
  r.writeHead(404); r.end();
}).listen(0);
const O = `http://127.0.0.1:${srv.address().port}`, b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), fails = new Set();
const OUT = path.join(SC, 'hl', 'shots'); fs.mkdirSync(OUT, { recursive: true });
const LEAD = 'p_mpyokpca'; const secrets = S.genres.flatMap(g => [g.genre, g.album]).filter(w => !['Pop', 'Rock', 'Encore', 'Stadium', 'Electronic'].includes(w));
async function open(scen, { me, admin, w = 390, h = 844, url = '/#home' } = {}) {
  cur = scen; const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: process.env.SHOTS ? 2 : 1 });
  await ctx.addInitScript(([me, admin]) => { for (const k of ['mh-howto-seen', 'mh-who-asked']) localStorage.setItem(k, '1'); if (me) localStorage.setItem('aa-me', me);
    if (admin) { localStorage.setItem('july-heat-admin', 'admin'); localStorage.setItem('july-heat-token', `admin.${Math.floor(Date.now() / 1000) + 86400}.sig`); } }, [me, admin]);
  const p = await ctx.newPage(); p.on('pageerror', e => fails.add(`${scen}: ${e.message}`));
  await p.route(u => !u.href.startsWith(O), r => { const u = r.request().url(); const f = /html-to-image/.test(u) ? 'h2i.js' : /react-dom/.test(u) ? 'react-dom.js' : /react/.test(u) ? 'react.js' : null;
    if (f) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f)) }); if (/savemyplay/.test(u)) return r.fulfill({ contentType: 'application/json', body: '{"clips":[]}', headers: { 'access-control-allow-origin': '*' } }); return r.abort(); });
  await p.goto(O + url); await p.waitForFunction(() => document.querySelector('#root')?.innerText.length > 20, null, { timeout: 20000 });
  await p.evaluate(() => Promise.all([document.fonts.load('40px Anton'), document.fonts.load("600 16px 'Familjen Grotesk'")])); return p;
}
const audit = p => p.evaluate(() => {
  const out = [], rgb = c => (c.match(/[\d.]+/g) || []).map(Number), L = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  if (document.documentElement.scrollWidth > innerWidth + 1) out.push('scrolls sideways by ' + (document.documentElement.scrollWidth - innerWidth));
  if (![...document.fonts].some(f => f.family === 'Anton' && f.status === 'loaded')) out.push('Anton not drawn');
  const w = document.createTreeWalker(document.querySelector('#root'), NodeFilter.SHOW_TEXT);
  while (w.nextNode()) { const t = w.currentNode, s = t.textContent.trim().replace(/^[■●›]$/, ''), e = t.parentElement; if (!s || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const r = document.createRange(); r.selectNodeContents(t); const q = r.getBoundingClientRect(); if (!q.width) continue; const cs = getComputedStyle(e);
    if (e.scrollWidth > e.clientWidth + 1 && cs.overflowX !== 'visible' && e.clientWidth && cs.textOverflow !== 'ellipsis') out.push(`cut: "${s.slice(0, 30)}"`);
    if ((q.right > innerWidth + 1 || q.left < -1) && !e.closest('.hl-shelf,.mn-pills,.mh-clipgrid,[class*=pills]')) out.push(`off the glass: "${s.slice(0, 30)}"`);
    // the flat ground under the run: stop at a picture, a gradient or a positioned layer over one
    let bg = null, a = e, layers = []; for (; a; a = a.parentElement) { const c = getComputedStyle(a), v = rgb(c.backgroundColor); if (c.backgroundImage !== 'none' && !a.matches('.hl-ticket')) { layers = null; break; } if (a.matches('.hl-hero,.mn-hero,.mh-leader,.mh-takehero,.mh-loot,.mh-story,.mh-mback,.mh-split2,.mh-moment,.mh-slides')) { layers = null; break; }
      if (a.matches('.hl-ticket') && !a.hasAttribute('data-live')) { layers.push([255, 74, 20, 1]); break; } if (v.length && (v[3] === undefined || v[3] > 0)) { layers.push([v[0], v[1], v[2], v[3] ?? 1]); if ((v[3] ?? 1) === 1) break; } }
    if (!layers) continue; let g = [255, 255, 255]; for (const l of layers.reverse()) g = g.map((x, i) => x * (1 - l[3]) + l[i] * l[3]);
    const f = rgb(cs.color); const fa = f[3] ?? 1, fg = g.map((x, i) => x * (1 - fa) + f[i] * fa); const [x, y] = [L(fg), L(g)].sort((m, n) => n - m), cr = (x + .05) / (y + .05), big = parseFloat(cs.fontSize) >= 24;
    if (cr < (big ? 3 : 4.5)) out.push(`contrast ${cr.toFixed(2)} "${s.slice(0, 24)}" ${e.className || e.tagName}`);
  }
  return [...new Set(out)];
});
const rank = await (async () => { const p = await open('mid'); const r = await p.evaluate(async () => { const st = (await (await fetch('/state')).json()).state; return st.players.map(x => ({ id: x.id, name: x.name, n: calcPlayerStats(x.id, st.sessions).totalPts })).filter(x => x.n > 0).sort((a, b) => b.n - a.n); }); await p.close(); return r; })();
const me = rank[4], RUNS = { launch: ['home', 'jobs', 'wanted', 'me', 'crew', 'take', 'howto', 'who', 'session/1', 'loading'], mid: ['home', 'jobs', 'wanted', 'me', 'crew', 'card/' + rank[0].id, 'take', 'session/5', 'session/2', 'recap/2', 'rival', 'nightshare/2/champions', 'share/card/' + me.id] };
for (const [sc, list] of Object.entries(RUNS)) { if (process.env.ONLY && process.env.ONLY !== sc) continue;
  const p = await open(sc, { me: sc === 'mid' ? me.id : null }), html = await p.content();
  for (const w of secrets) if (new RegExp(`(?<![\\w])${w}(?![\\w])`, 'i').test(html)) fails.add(`SECRET in the page: ${w}`);
  for (const h of list) { if (process.env.SCREENS && !process.env.SCREENS.split(',').some(x => h.startsWith(x))) continue;
    await p.evaluate(h => { location.hash = h; scrollTo(0, 0); }, h); await p.waitForTimeout(1300);
    for (const x of await audit(p)) fails.add(`${sc}/${h.replace(/p_\w+/, 'x')}: ${x}`);
    if (process.env.SHOTS) await p.screenshot({ path: path.join(OUT, `${sc}-${h.replace(/\W+/g, '-').slice(0, 24)}.png`), fullPage: !!process.env.FULL && !/loading|share|rival/.test(h) }); }
  await p.context().close(); }
if (!process.env.ONLY && !process.env.SCREENS) {
  const p = await open('mid', { admin: true, url: '/#wanted' }); await p.waitForTimeout(600);
  const pts = await p.evaluate(() => [...document.querySelectorAll('.mh-wrow')].slice(0, 12).map(e => e.id.slice(2)));
  if (pts.join() !== rank.slice(1, 13).map(x => x.id).join() && new Set(rank.slice(0, 13).map(x => x.n)).size === 13) fails.add('the charts are not in the engine\'s order');
  const m = SCEN.mid.sessions[4].groupMatches.find(x => !x.winner); await p.evaluate(h => { location.hash = h; }, `live/5/${m.id}`); await p.waitForTimeout(700);
  for (let i = 0; i < 6; i++) await p.locator('button', { hasText: '+1' }).first().click(); for (let i = 0; i < 2; i++) await p.locator('button', { hasText: '+1' }).nth(1).click();
  await p.locator('button', { hasText: /^Lock/i }).first().click(); await p.waitForTimeout(300); await p.locator('button', { hasText: /^(Yes|Lock)/i }).last().click(); await p.waitForTimeout(3500);
  const s = saves.length && JSON.stringify(saves.at(-1)).match(new RegExp(`"id":"${m.id}"[^}]*\\}[^}]*`)); if (!s || !/"t1":6/.test(s[0])) fails.add('a locked score did not reach /save');
}
await b.close(); srv.close(); console.log(fails.size ? [...fails].join('\n') + `\n${fails.size} faults` : 'HEADLINERS app ok'); process.exit(fails.size ? 1 : 0);
