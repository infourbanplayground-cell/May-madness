// National's sign-up post and new-session form, run in the BUILT app against a
// National state (default: the live copy in <scratch>/na-live.json).
//   python3 build-national-app.py && node ops/check-national-signup.mjs
// Owner, 29 Nov 2026: the draft post said "Sun 29 Nov", no 2X and no final
// round, for the Mon 30 Nov double final. The draft defaulted to TOMORROW and
// 2X is keyed to the date. Mounts the real DraftReminderModal and
// CreateSessionModal and reads what they draw, so the defaults are the ones a
// tap would get. Prints the post. APP=<build> to point at another build.
import { chromium } from 'playwright';
import fs from 'fs'; import http from 'http'; import path from 'path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SC = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const APP = process.env.APP || 'national-index.html';
const STATE = JSON.parse(fs.readFileSync(process.env.STATE || path.join(SC, 'na-live.json'), 'utf8')).state;
const BID = fs.existsSync(path.join(ROOT, APP + '.version')) ? fs.readFileSync(path.join(ROOT, APP + '.version'), 'utf8').trim() : '';
const CFG = JSON.parse(fs.readFileSync(path.join(ROOT, 'national-season.json'), 'utf8'));
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const json = o => { r.writeHead(200, { 'Content-Type': 'application/json' }); r.end(JSON.stringify(o)); };
  if (u === '/' || u === '/index.html') { r.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); return r.end(fs.readFileSync(path.join(ROOT, APP))); }
  if (u === '/version.txt') { r.writeHead(200); return r.end(BID + '\n'); }
  if (u === '/state') return json({ ok: true, state: STATE, version: 1 });
  if (u === '/photos') return json({ ok: true, photos: {} });
  if (u === '/session-photos') return json({ ok: true, photos: {} });
  r.writeHead(404); r.end();
}).listen(0);
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const pg = await browser.newPage({ viewport: { width: 390, height: 844 } });
const errs = []; pg.on('pageerror', e => errs.push(e.message));
await pg.route('**/unpkg.com/**', r => { const u = r.request().url(); const f = /babel/.test(u) ? 'babel.js' : /react-dom/.test(u) ? 'react-dom.js' : 'react.js';
  r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') }); });
await pg.route('**/cdn.tailwindcss.com/**', r => r.fulfill({ status: 200, contentType: 'application/javascript', body: '' }));
await pg.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
await pg.route('**/api.savemyplay.com/**', r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"clips":[]}' }));
await pg.goto(`http://127.0.0.1:${srv.address().port}/`, { waitUntil: 'load' });
await pg.waitForFunction(() => typeof generateReminderText === 'function' && typeof DraftReminderModal === 'function', null, { timeout: 60000 });
const out = await pg.evaluate(async (state) => {
  const leaderboard = state.players.map(p => { const s = calcPlayerStats(p.id, state.sessions);
    return { player: p, ...s }; }).sort((a, b) => b.totalPts - a.totalPts);
  const mount = async el => { const d = document.createElement('div'); document.body.appendChild(d);
    ReactDOM.createRoot(d).render(el); await new Promise(r => setTimeout(r, 400)); return d; };
  const d1 = await mount(React.createElement(DraftReminderModal, { onClose() {}, state, leaderboard }));
  const post = [...document.querySelectorAll('textarea, pre')].map(e => e.value || e.textContent).find(t => /Drop name/.test(t)) || '';
  const draftDate = (document.querySelector('input[type=date]') || {}).value;
  d1.remove();
  const d2 = await mount(React.createElement(CreateSessionModal, { onClose() {}, onCreate: (...a) => { window.__created = a; }, count: state.sessions.length }));
  const ins = [...d2.querySelectorAll('input[type=date]')].map(i => i.value);
  const checks = [...d2.querySelectorAll('input[type=checkbox]')].map(i => i.checked);
  // tap the form's own create button: what it hands onCreate is what is saved
  const go = [...d2.querySelectorAll('button')].filter(b => /create|add|start/i.test(b.textContent)).pop();
  if (go) { go.click(); await new Promise(r => setTimeout(r, 200)); }
  const created = window.__created ? { name: window.__created[0], date: window.__created[1], double: window.__created[5] } : null;
  const toggles = [...d2.querySelectorAll('button')].map(b => b.textContent.trim()).filter(t => /double|2x/i.test(t));
  return { post, draftDate, createDate: ins[0], created, checks, toggles, html2x: /double|2x/i.test(d2.innerText) ? d2.innerText.match(/.{0,40}(double|2X).{0,40}/i)[0] : '' };
}, STATE);
const fails = []; const ok = (c, m) => { if (!c) { fails.push(m); console.log('  FAIL ' + m); } };
const next = CFG.nights[STATE.sessions.length];
const nextDouble = CFG.doubleNights.includes(next);
const isLast = STATE.sessions.length + 1 >= CFG.nights.length;
const lab = new Date(next + 'T12:00:00Z').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' });
console.log(out.post + '\n');
ok(!errs.length, 'page errors: ' + errs.join(' | '));
ok(out.draftDate === next, `draft opens on ${out.draftDate}, the next scheduled night is ${next}`);
ok(out.createDate === next, `new session opens on ${out.createDate}, the next scheduled night is ${next}`);
ok(out.post.includes(lab), `post does not carry ${lab}`);
ok(!nextDouble || /DOUBLE POINTS/.test(out.post), 'a double night with no DOUBLE POINTS line');
ok(nextDouble || !/DOUBLE POINTS/.test(out.post), 'DOUBLE POINTS on a night that is not double');
ok(!isLast || /FINAL ROUND/.test(out.post), 'the last night does not say FINAL ROUND');
ok(!/session.? left · this is where/.test(out.post), 'the old "N sessions left" line is back');
ok(!/COUNTS TWICE/i.test(out.post), 'claims every point counts twice (2X skips the streak bonus)');
ok(out.created && out.created.date === next, `the form saves date ${out.created && out.created.date}, wanted ${next}`);
ok(out.created && !!out.created.double === nextDouble, `the form saves 2X=${out.created && out.created.double} for ${next}, wanted ${nextDouble}`);
console.log(`new-session form saves: ${JSON.stringify(out.created)}`);
await browser.close(); srv.close();
console.log(fails.length ? `\n${fails.length} FAILED` : '\nsignup: all clear');
process.exit(fails.length ? 1 : 0);
