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
const SC = process.env.SC || '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad', ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const J = f => JSON.parse(fs.readFileSync(path.join(SC, 'hl', f), 'utf8')), S = JSON.parse(fs.readFileSync(path.join(ROOT, 'headliners-season.json')));
const NI = +(process.env.NIGHT || 1), GN = S.genres[NI - 1], lookTour = () => JSON.stringify([{ n: NI, genre: GN.genre, album: GN.album, look: 'x', ...JSON.parse(fs.readFileSync(path.join(ROOT, `brand/headliners/looks/n${NI}/look.json`), 'utf8')) }]);
const launch = J('headliners.json').state, mid = J('heist.json').state;
mid.sessions = mid.sessions.slice(0, 5).map((s, i) => ({ ...s, date: S.nights[i], name: `Night ${i + 1}`, doublePoints: false }));
{ const s = mid.sessions[4]; s.completed = false; s.bracket = {}; s.groupMatches.slice(10).forEach(m => { delete m.winner; delete m.score; delete m.lossType; delete m.resultAt; }); }
// r1 / r1done: night ONE on its own, half played and finished, for a night's look
const half = s => { s.completed = false; s.bracket = {}; s.groupMatches.slice(10).forEach(m => { delete m.winner; delete m.score; delete m.lossType; delete m.resultAt; }); return s; };
const solo = f => { const st = J('heist.json').state; const s = { ...st.sessions[4], date: S.nights[NI - 1], name: `Night ${NI}`, doublePoints: false }; st.sessions = [f(s)]; return st; };
const ko = s => { s.completed = false; for (const k of ['sf', 'final']) for (const m of [].concat(s.bracket[k] || [])) for (const f of ['winner', 'score', 'lossType', 'resultAt']) delete m[f]; if (s.bracket.final) s.bracket.final = Array.isArray(s.bracket.final) ? [] : null; return s; };
const quiet = s => { half(s); delete s.groupMatches[s.groupMatches.length - 1].onCourtAt; return s; };
const five = s => { half(s); s.groupCount = 5; const E = s.teams.filter(t => t.group === 'A').map(t => ({ ...t, id: t.id + 'e', group: 'E' })); s.teams.push(...E); return s; };
const SCEN = { r1five: solo(five), r1call: solo(quiet), r1ko: solo(ko), launch, mid, r1: solo(half), r1done: solo(s => s) }, saves = []; let cur = 'mid', tour = process.env.TOUR || (process.env.NIGHT ? lookTour() : '[]');
const T = { '.js': 'application/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json' };
const DIRS = [['/assets/fonts/brand/', 'brand/fonts/'], ['/assets/fonts/headliners/', 'brand/headliners/fonts/'], ['/assets/art/', 'brand/headliners/art/'], ['/assets/up-logo-tight.png', 'brand/heist/up-logo-tight.png'], ['/assets/history.json', 'brand/headliners/history.json'], ['/assets/', 'brand/headliners/'], ['/prints/', 'brand/headliners/prints/'], ['/looks/', 'brand/headliners/looks/']];
const APP = fs.readFileSync(path.join(ROOT, process.env.APP || 'headliners-index.html'));
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), send = (t, b) => { r.writeHead(200, { 'Content-Type': t }); r.end(b); }, json = o => send('application/json', JSON.stringify(o));
  if (u === '/') return send('text/html; charset=utf-8', APP);
  if (u === '/tour.js') return send('application/javascript', `window.HL_TOUR=${tour};`);
  if (u === '/version.txt') return send('text/plain', fs.readFileSync(path.join(ROOT, 'headliners-index.html.version')));
  if (u === '/state') return json({ ok: true, state: SCEN[cur], version: 1 });
  if (u === '/photos') return json(J('photos.json')); if (u === '/session-photos') return json({ ok: true, photos: {} });
  if (u === '/api/roster') return json(JSON.parse(JSON.stringify(J('roster.json')).replaceAll('/players/', '/studio/'))); if (u === '/api/loot' || u === '/api/lineup') return json({ ok: true, art: process.env.ART ? JSON.parse(process.env.ART) : {} });
  if (u === '/save') { let b = ''; q.on('data', c => b += c); q.on('end', () => { saves.push(JSON.parse(b)); json({ ok: true, version: 2 }); }); return; }
  // as the live site: /studio/ = the dots, /studio/c/ = the plain photo
  if (/^\/(players|studio)\//.test(u)) for (const d of u.startsWith('/studio/c/') ? ['pl2'] : u.startsWith('/studio/') ? ['dots', 'portraits'] : ['portraits']) { const f = path.join(SC, d, path.basename(u)); if (fs.existsSync(f)) return send('image/jpeg', fs.readFileSync(f)); }
  for (const [a, b] of DIRS) if (u.startsWith(a)) { const f = path.join(ROOT, b + u.slice(a.length)); if (fs.existsSync(f) && fs.statSync(f).isFile()) return send(T[path.extname(f)] || 'x', fs.readFileSync(f)); }
  r.writeHead(404); r.end();
}).listen(0);
const O = `http://127.0.0.1:${srv.address().port}`, b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), fails = new Set();
const OUT = path.join(SC, 'hl', process.env.NIGHT ? 'shots-n' + NI : 'shots'); fs.mkdirSync(OUT, { recursive: true });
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
    if ((q.right > innerWidth + 1 || q.left < -1) && !e.closest('.mhw-tick,.mhw-foot,.hl-shelf,.mn-pills,.mh-clipgrid,[class*=pills]')) out.push(`off the glass: "${s.slice(0, 30)}"`);
    // the flat ground under the run: stop at a picture, a gradient or a positioned layer over one
    let bg = null, a = e, layers = []; for (; a; a = a.parentElement) { const c = getComputedStyle(a), v = rgb(c.backgroundColor); if (c.backgroundImage !== 'none' && !a.matches('.hl-ticket')) { layers = null; break; } if (a.matches('.hl-hero,.mn-hero,.mh-leader,.mh-takehero,.mh-loot,.mh-story,.mh-mback,.hp,.mh-split2,.mh-moment,.mh-slides')) { layers = null; break; }
      if (a.matches('.hl-ticket') && !a.hasAttribute('data-live')) { layers.push([255, 74, 20, 1]); break; } if (v.length && (v[3] === undefined || v[3] > 0)) { layers.push([v[0], v[1], v[2], v[3] ?? 1]); if ((v[3] ?? 1) === 1) break; } }
    if (!layers) continue; let g = [255, 255, 255]; for (const l of layers.reverse()) g = g.map((x, i) => x * (1 - l[3]) + l[i] * l[3]);
    const f = rgb(cs.color); const fa = f[3] ?? 1, fg = g.map((x, i) => x * (1 - fa) + f[i] * fa); const [x, y] = [L(fg), L(g)].sort((m, n) => n - m), cr = (x + .05) / (y + .05), big = parseFloat(cs.fontSize) >= 24;
    if (cr < (big ? 3 : 4.5)) out.push(`contrast ${cr.toFixed(2)} "${s.slice(0, 24)}" ${e.className || e.tagName}`);
  }
  return [...new Set(out)];
});
// WALL=1: the big screen and the kiosk. TOUR defaults to night 1 revealed with its look.
if (process.env.WALL) {
  tour = process.env.TOUR || lookTour();
  const V = [['kiosk', '/?kiosk&lite=0', 'r1'], ['pick', '/?kiosk&lite=0', 'r1', /enter a score/i], ['check', '/?kiosk&lite=0', 'r1', /soundcheck/i], ['flash', '/?tv=1&lite=0', 'r1'], ['t-bracket', '/?kiosk&lite=0', 'r1ko', /bracket/i], ['t-tonight', '/?kiosk&lite=0', 'r1ko', /^tonight/i], ['t-charts', '/?kiosk&lite=0', 'r1ko', /^charts/i], ['t-artists', '/?kiosk&lite=0', 'r1ko', /^artists/i], ['five', '/?kiosk&lite=0', 'r1five'], ['call', '/?tv=1&lite=0', 'r1call'], ['t-final', `/?kiosk&lite=0&s=${SCEN.r1done.sessions[0].id}`, 'r1done', /bracket/i], ['done', `/?tv=1&lite=0&s=${SCEN.r1done.sessions[0].id}`, 'r1done'], ['tv', '/?tv=1&lite=0', 'r1', null, 1920, 1080], ['small', '/?kiosk&lite=0', 'r1', null, 1080, 1744], ['soon', `/?kiosk&lite=0&s=${(launch.sessions[NI - 1] || {}).id}`, 'launch']];
  for (const [n, url, sc, tap, w = 1080, h = 1920] of V) { if (process.env.SCREENS && !process.env.SCREENS.split(',').includes(n)) continue;
    const p = await open(sc, { admin: true, url, w, h }); await p.waitForTimeout(1800); if (n === 'flash') { const st = SCEN.r1.sessions[0], m = st.groupMatches.find(x => !x.winner), was = JSON.parse(JSON.stringify(m)); Object.assign(m, { winner: 'team1', score: { t1: 6, t2: 2 }, lossType: 'competitive', resultAt: Date.now() }); await p.waitForSelector('.mhw-flash', { timeout: 20000 }).catch(() => fails.add('flash: a new result did not take the screen over')); await p.waitForTimeout(1500); for (const k of Object.keys(m)) delete m[k]; Object.assign(m, was); }
    if (n === 'call') { const st = SCEN[sc].sessions[0], m = st.groupMatches[st.groupMatches.length - 1]; m.onCourtAt = Date.now(); m.court = 2; await p.waitForSelector('.mhw-call', { timeout: 20000 }).catch(() => fails.add('call: nobody was called up')); await p.waitForTimeout(1300); delete m.onCourtAt; delete m.court; }
    if (tap) { await p.locator('button', { hasText: tap }).first().click(); await p.waitForTimeout(700); }
    for (const x of await p.evaluate(() => [...document.querySelectorAll('.mhw-panel, .mhw-now')].flatMap(P => { const B = P.getBoundingClientRect(); return [...P.querySelectorAll('*')].filter(e => !e.children.length && e.textContent.trim()).filter(e => { const q = e.getBoundingClientRect(); return q.height && q.bottom > B.bottom + 8; }).map(e => 'runs out of its panel: ' + e.textContent.trim()); }))) fails.add(`${n}: ${x}`);
    for (const x of await audit(p)) fails.add(`${n}: ${x}`); await p.screenshot({ path: path.join(OUT, `w-${n}.png`) }); await p.context().close(); }
  await b.close(); srv.close(); console.log(fails.size ? [...fails].join('\n') : 'the big screen ok'); process.exit(fails.size ? 1 : 0);
}
// EXPORT=1 NIGHT=n: the FILE of every post, through the Share button, beside what the screen shows (a picture the export drops is a hole on the club page; one name fitted a hair smaller reads up to 31, a dropped picture 48 and up)
// SHARELOOK=1: the share sheet's picture switch. Dots first, "No dots" swaps every face, and the FILE follows
if (process.env.SHARELOOK) { const who = process.env.WHO || 'p_mptqpbkf_p7qv5';
  for (const [sc, k] of [['launch', 'card'], ['launch', 'contenders'], ['mid', 'card']]) { const p = await open(sc, { me: who, url: `/#share/${k}/${who}` }), seen = [];
    for (const want of ['dots', 'plain']) { if (want === 'plain') { const b = p.locator('button', { hasText: 'No dots' }); if (!await b.count()) { fails.add(`${sc} ${k}: no switch`); break; } await b.click(); }
      await p.waitForTimeout(700); const src = await p.$$eval('.mh-sharescale img', l => l.filter(i => i.src.includes('/studio/')).map(i => [new URL(i.src).pathname, i.complete && i.naturalWidth > 0]));
      if (!src.length || src.some(([u, ok]) => !ok || u.startsWith('/studio/c/') !== (want === 'plain'))) fails.add(`${sc} ${k} ${want}: wrong picture ${JSON.stringify(src.slice(0, 2))}`);
      for (const x of await audit(p)) fails.add(`${sc} ${k} ${want}: ${x}`);
      await p.evaluate(() => { window.__mhLastExport = null; }); await p.locator('button', { hasText: 'Share image' }).first().click(); await p.waitForFunction(() => window.__mhLastExport, null, { timeout: 40000 }).catch(() => fails.add(`${sc} ${k}: did not export`));
      const png = Buffer.from((await p.evaluate(() => new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(window.__mhLastExport); }))).split(',')[1], 'base64'); fs.writeFileSync(path.join(OUT, `look-${sc}-${k}-${want}.png`), png); seen.push(png.toString('base64'));
      await p.locator('.mh-close', { hasText: 'back' }).click(); if (want === 'dots') await p.screenshot({ path: path.join(OUT, `look-${sc}-${k}-sheet.png`) }); }
    if (seen[0] === seen[1]) fails.add(`${sc} ${k}: both files are the same`); await p.context().close(); }
  // the campaign poster has no player on it, so it offers no switch
  { const p = await open('launch', { me: who, url: '/#share/poster' }); await p.waitForTimeout(700); if (await p.locator('button', { hasText: 'No dots' }).count()) fails.add('poster: a switch with nothing to switch'); }
  console.log([...fails].join('\n') || 'ok'); await b.close(); srv.close(); process.exit(fails.size ? 1 : 0); }
if (process.env.EXPORT) { for (const k of ['tables', 'bracket', 'champions', 'single', 'draw', 'points']) { if (process.env.SCREENS && !process.env.SCREENS.includes(k)) continue; const p = await open('r1done', { url: `/#nightshare/${NI}/${k}`, w: 430, h: 1100 }); await p.waitForTimeout(1500);
    const shot = path.join(OUT, `see-${k}.png`), file = path.join(OUT, `file-${k}.png`); await p.locator('.mh-story').screenshot({ path: shot });
    await p.locator('button', { hasText: 'Share image' }).first().click(); await p.waitForFunction(() => window.__mhLastExport, null, { timeout: 40000 }).catch(() => fails.add(k + ': did not export'));
    fs.writeFileSync(file, Buffer.from(await p.evaluate(async () => { const f = new FileReader(); f.readAsDataURL(window.__mhLastExport); await new Promise(r => f.onload = r); return f.result.split(',')[1]; }), 'base64')); await p.context().close();
    const { execFileSync } = await import('node:child_process'); const d = +execFileSync('python3.13', ['-c', `from PIL import Image, ImageFilter; import numpy as np
a,b=[np.asarray(Image.open(f).convert('RGB').resize((208,370),Image.LANCZOS).filter(ImageFilter.GaussianBlur(2)),float) for f in ('${shot}','${file}')]
d=abs(a-b).mean(-1)[8:-8,8:-8]; print(round(max(d.mean()*4, np.asarray(Image.fromarray(d.clip(0,255).astype('uint8')).resize((13,23),Image.BOX),float).max()),1))`]).toString(); console.log(NI, k, 'largest difference in any patch', d); if (d > 40) fails.add(`${k}: the file is not what the screen shows (${d})`); }
  await b.close(); srv.close(); console.log(fails.size ? [...fails].join('\n') : 'the files match the screen'); process.exit(fails.size ? 1 : 0); }
// FIVE=1 NIGHT=n: a 20-team night (five groups, two play-offs, the longest names) through the night's own tables and knockout posts
if (process.env.FIVE) { const p = await open("r1done", { url: `/#nightshare/${NI}/tables`, w: 430, h: 780 }); await p.waitForTimeout(1500);
  for (const k of NI === 1 ? ['tables', 'bracket'] : ['tables', 'bracket', 'champions', 'single', 'lineup', 'draw', 'points']) { const bad = await p.evaluate(async ([k, no]) => { const F = ['Mohammed', 'Muether', 'AlMuntaser', 'Abdulrahman', 'Hassan', 'Sulieman', 'Zak', 'Eathar', 'KB7', 'Muatasim'], T = i => ({ id: 't' + i, players: [0, 1].map(j => { const n = F[(i * 3 + j * 7) % 10]; return { id: 'x' + i + j, first: n, name: n }; }) }), M = (a, b2, x, y) => ({ ta: T(a), tb: T(b2), ga: x, gb: y, winner: x > y ? 'a' : 'b' });
      const N = { started: true, teams: [], groups: Object.fromEntries('ABCDE'.split('').map((g, i) => [g, { done: true, matches: [], standings: [0, 1, 2, 3].map(j => ({ ...T(i * 4 + j), pos: j + 1, w: 3 - j, q: j < 2 })) }])), knockout: { po: [M(1, 5, 6, 3), M(9, 13, 4, 6)], qf: [M(0, 1, 6, 5), M(4, 8, 3, 6), M(12, 2, 6, 1), M(16, 13, 6, 4)], sf: [M(0, 8, 6, 5), M(12, 16, 2, 6)], final: M(0, 16, 9, 8) }, champion: { team: T(0) } };
      const X = window.HL_POSTS[no][k], at = document.querySelector('.mh-story').parentElement, d = document.createElement('div'); d.id = 'five'; d.dataset.night = no; d.style.cssText = 'position:fixed;left:0;top:0;width:416px;height:740px;z-index:9999'; document.getElementById('five')?.remove(); document.body.append(d); (ReactDOM.createRoot ? ReactDOM.createRoot(d) : { render: e => ReactDOM.render(e, d) }).render(React.createElement(X, { D: { sessions: [] }, s: { no, date: '2027-01-11', time: '17:30' }, N, ...(k === 'single' ? { t: T(16), ...hlBest({ N, t: T(16) }) } : k === 'lineup' ? { m: { ...N.knockout.qf[1], round: 'qf', n: 2 }, ...hlMatch({ m: { ...N.knockout.qf[1], round: 'qf', n: 2 } }) } : k === 'draw' ? { gs: Object.keys(N.groups).map(g => [g, N.groups[g].standings]) } : k === 'points' ? { note: 'Points from this night. Streak bonus not included.', T: ['Abdulrahman Al Harthi', 'Mohammed Siyabi', 'AlMuntaser Al Hasni', 'Zak', 'Hassan Salhi', 'Muatasim Sabri', 'KB7', 'Eathar'].map((n, i) => ({ id: 'y' + i, name: n, first: n.split(' ')[0], points: 33 - i * 4, rank: i + 1 })) } : {}) })); await new Promise(r => setTimeout(r, 900)); if (typeof mhFitAll === 'function') mhFitAll(); await new Promise(r => setTimeout(r, 200));
      const S2 = d.querySelector('.hp'), B = S2.getBoundingClientRect(), out = [], foot = d.querySelector('.hp-foot').getBoundingClientRect(); for (const e of d.querySelectorAll('.hp *')) { if (e.children.length || !e.textContent.trim()) continue; const r = document.createRange(); r.selectNodeContents(e); const q = r.getBoundingClientRect(); if (q.left < B.left || q.right > B.right) out.push('off: ' + e.textContent); if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'visible') out.push('cut: ' + e.textContent); if (!e.closest('.hp-foot') && q.bottom > foot.top + 2) out.push('under the foot: ' + e.textContent); } return out; }, [k, NI]);
    for (const x of new Set(bad)) fails.add(`${k}: ${x}`); await p.waitForTimeout(50); await p.locator('#five').screenshot({ path: path.join(OUT, `five-${k}.png`) }); }
  await b.close(); srv.close(); console.log(fails.size ? [...fails].join('\n') : 'five groups ok'); process.exit(fails.size ? 1 : 0); }
// LINEUPS=r1done|r1: the ripped poster for EVERY match of a night (played, unplayed, no score) and one real export
if (process.env.LINEUPS) { const ANIM = p => p.evaluate(() => [...document.querySelectorAll('.mh-story *')].map(e => [e.className, getComputedStyle(e).animationName]).filter(x => x[1] !== 'none').map(x => x.join(' ')));
  tour = lookTour();
  const d = path.join(OUT, 'lineups-' + (process.env.LINEUPS === 'r1' ? 'r1' : 'r1done')); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d); let n = 0;
  for (const sc of [process.env.LINEUPS === 'r1' ? 'r1' : 'r1done']) { const p = await open(sc, { url: `/#nightshare/${NI}/lineup` }); await p.waitForSelector('.mh-luselect'); const c = await p.locator('.mh-luselect option').count();
    const look = async tag => { await p.waitForTimeout(250); n++; for (const x of await ANIM(p)) fails.add('animates, so the export catches it mid-way: ' + x); for (const x of await audit(p)) fails.add(`${tag}: ${x}`);
      for (const x of await p.evaluate(() => { const F = document.querySelector('.mh-story').getBoundingClientRect(), q = e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); }, out = [], score = document.querySelector('.hp-ripres, [class*="-score"], .bk-spray, .ar-coin').getBoundingClientRect(); for (const e of document.querySelectorAll('.hp .mh-fitline')) { const b = q(e); if (b.left < F.left || b.right > F.right) out.push('off the post: ' + e.innerText); if (e.scrollWidth > e.clientWidth + 1) out.push('cut: ' + e.innerText); }
        for (const e of document.querySelectorAll('.hp-ripname')) { const b = q(e); if (b.left < F.left || b.right > F.right) out.push('name off the poster: ' + e.innerText); if ((e.firstChild.scrollWidth > e.firstChild.clientWidth + 1) || b.height < 14) out.push('name too small: ' + e.innerText); }
        const tag = document.querySelector('.hp-ripnext, .hp [class*="-next"]'); if (tag) { const b = tag.getBoundingClientRect(); if (b.right > score.left + 8 && b.left < score.right - 8 && b.bottom > score.top && b.top < score.bottom) out.push('the winner\'s tape is over the score'); }
        if ([...document.querySelectorAll('.hp-cut')].some(i => !i.naturalWidth)) out.push('a player did not draw'); return out; })) fails.add(`${tag}: ${x}`);
      await p.locator('.mh-story').screenshot({ path: path.join(d, tag + '.png') }); };
    for (let i = 0; i < c; i++) { await p.locator('.mh-luselect').selectOption(String(i)); await look(`${sc}-${String(i).padStart(2, '0')}`); }
    if (sc === 'r1done') { await p.locator('button', { hasText: 'No score' }).click(); await look('noscore'); if (await p.locator('.hp-ripnext, .hp [class*="-next"]').count()) fails.add('no score, but the winner is still named');
      await p.locator('button', { hasText: 'Show score' }).click(); await p.locator('.mh-luselect').selectOption(String(c - 1)); await p.locator('button', { hasText: 'Share image' }).first().click(); await p.waitForFunction(() => window.__mhLastExport, null, { timeout: 25000 });
      fs.writeFileSync(path.join(d, 'export.png'), Buffer.from(await p.evaluate(async () => { const f = new FileReader(); f.readAsDataURL(window.__mhLastExport); await new Promise(r => f.onload = r); return f.result.split(',')[1]; }), 'base64')); }
    await p.context().close(); }
  await b.close(); srv.close(); console.log(fails.size ? [...fails].join('\n') : `${n} line-ups ok`); process.exit(fails.size ? 1 : 0);
}
const rank = await (async () => { const p = await open('mid'); const r = await p.evaluate(async () => { const st = (await (await fetch('/state')).json()).state; return st.players.map(x => ({ id: x.id, name: x.name, n: calcPlayerStats(x.id, st.sessions).totalPts })).filter(x => x.n > 0).sort((a, b) => b.n - a.n); }); await p.close(); return r; })();
const me = rank[4], RUNS = { ...(process.env.ONLY === 'r1done' ? { r1done: ['home', `session/${NI}`, `recap/${NI}`, ...['draw', 'tables', 'bracket', 'champions', 'points', 'lineup', 'single'].map(k => `nightshare/${NI}/` + k)] } : {}), launch: ['home', 'jobs', 'wanted', 'me', 'crew', 'take', 'howto', 'who', 'session/1', 'loading', 'share/card/' + rank[0].id], mid: ['home', 'jobs', 'wanted', 'me', 'crew', 'card/' + rank[0].id, 'take', 'session/5', 'session/2', 'recap/2', 'rival', 'nightshare/2/champions', 'share/card/' + me.id] };
for (const [sc, list] of Object.entries(RUNS)) { if (process.env.ONLY && process.env.ONLY !== sc) continue;
  const p = await open(sc, { me: sc !== 'launch' ? me.id : null }), html = await p.content();
  for (const w of process.env.NIGHT ? [] : secrets) if (new RegExp(`(?<![\\w])${w}(?![\\w])`, 'i').test(html)) fails.add(`SECRET in the page: ${w}`);
  for (const h of list) { if (process.env.SCREENS && !process.env.SCREENS.split(',').some(x => h.startsWith(x))) continue;
    await p.evaluate(h => { location.hash = h; scrollTo(0, 0); }, h); await p.waitForTimeout(1300);
    for (const x of await audit(p)) fails.add(`${sc}/${h.replace(/p_\w+/, 'x')}: ${x}`);
    if (process.env.SHOTS && h.startsWith('nightshare/')) await p.locator('.mh-story').screenshot({ path: path.join(OUT, `post-${h.split('/')[2]}.png`) });
    if (process.env.SHOTS) await p.screenshot({ path: path.join(OUT, `${sc}-${h.replace(/\W+/g, '-').slice(0, 24)}.png`), fullPage: !!process.env.FULL && !/loading|share|rival/.test(h) }); }
  // the shared FILE carries the look too: red band, painted title (html-to-image re-draws the card)
  if (sc === 'r1done') { await p.evaluate(n => { location.hash = `nightshare/${n}/champions`; window.__o = URL.createObjectURL; URL.createObjectURL = b => { if (/png/.test(b.type)) { const f = new FileReader(); f.onload = () => { window.__png = f.result; }; f.readAsDataURL(b); } return window.__o(b); }; }, NI); await p.waitForTimeout(900);
    await p.locator('button', { hasText: 'Share image' }).first().click(); await p.waitForFunction(() => window.__png, null, { timeout: 25000 }).catch(() => fails.add('the post did not export'));
    const png = await p.evaluate(() => window.__png || ''); if (png) { const b = Buffer.from(png.split(',')[1], 'base64'); fs.writeFileSync(path.join(OUT, 'export.png'), b); if (b.readUInt32BE(16) !== 1080 || b.readUInt32BE(20) !== 1920) fails.add('the export is not 1080x1920'); } }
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
