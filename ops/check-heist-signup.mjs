// The Heist sign-up post inside the BUILT app: generateReminderText (the
// sheet's own call) must be brand/heist/heist-signup-text.js — episode, venue,
// time, the count of teams in, the double, the final — run on the live state.
//   ssh urbanpadel 'curl -s localhost:3013/state' > $SC/he-live.json
//   node ops/check-heist-signup.mjs        (APP=<build> for another build)
import { chromium } from 'playwright';
import fs from 'fs';
import http from 'http';
import path from 'path';

const SC = process.env.SC || '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const app = fs.readFileSync(process.env.APP || 'heist-index.html', 'utf8');
const VERSION = fs.readFileSync('heist-index.html.version', 'utf8').trim();
const live = JSON.parse(fs.readFileSync(path.join(SC, 'he-live.json'), 'utf8'));
const S = JSON.parse(fs.readFileSync('heist-season.json', 'utf8'));
const srv = http.createServer((req, res) => {
  const u = (req.url || '/').split('?')[0];
  if (u === '/version.txt') { res.writeHead(200); return res.end(VERSION); }
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); res.end(app);
}).listen(0);
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 390, height: 844 } });
await p.route('**/unpkg.com/**', r => {
  const url = r.request().url(); const f = /react-dom/.test(url) ? 'react-dom.js' : /babel/.test(url) ? 'babel.js' : 'react.js';
  r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') });
});
await p.route('**/state', r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(live) }));
await p.route('**/photos', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true,"photos":{}}' }));
await p.route('**/api/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{}' }));
await p.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(`http://127.0.0.1:${srv.address().port}/`, { waitUntil: 'load' }); await p.waitForTimeout(4000);

let fails = 0; const say = (ok, m) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${m}`); if (!ok) fails++; };
const st = live.state || live;
const run = (sess, board) => p.evaluate(([sess, st, board]) => generateReminderText(sess, st, board), [sess, st, board]);
const slots = Array(16).fill('');
['Hamed & Qusai', 'Hassan & Khalid', 'Munther & Nawaf', 'Aimen & Odba', 'Majdi & Ak', 'Said & Faisal', 'Riyadh & Ghassan', 'mossa & Talal', 'amjad & Rawas'].forEach((x, i) => slots[i] = x);

const one = await run({ date: S.nights[0], signupSlots: slots, signupWaitlist: ['', '', ''] }, []);
say(!errs.length, `page errors: ${errs.join(' | ') || 'none'}`);
for (const want of ['NEW MISSION: THE BRIEFING', 'EP.01 of 09', '5:30 PM', 'Wed 2 Dec', 'Entry: 7 OMR per player',
  '14 OMR voucher for each winner', 'get a card', '🔗 https://heist.urbanpadel.om', '9 of 16 teams in', '1- Hamed & Qusai'])
  say(one.includes(want), `night one says "${want}"`);
say(!/Urban Playground|National|One flag|🎭|🩷|Al Hail/.test(one), 'no National copy, masks, hearts or location');
say(!/ \n/.test(one), 'no trailing spaces');

const full = slots.map((x, i) => x || `Team ${i + 1}`);
say((await run({ date: S.nights[3], signupSlots: full }, [])).includes('*FULL*'), 'a full list says FULL');

const last = await run({ date: S.finalsDate, doublePoints: true, signupSlots: slots.map((x, i) => i < 14 ? (x || `T${i}`) : '') },
  [{ player: { name: 'Hamed Amri' }, totalPts: 120, stats: { groupPlayed: 3 } }, { player: { name: 'Hassan Salhi' }, totalPts: 112, stats: { groupPlayed: 3 } }]);
for (const want of ['NEW MISSION: THE BIG SCORE', 'FINAL NIGHT', 'DOUBLE POINTS', 'LAST 2 SPOTS', '🚨 Hamed 120 · Hassan 112 (−8)', 'decided tonight'])
  say(last.includes(want), `final night says "${want}"`);

fs.writeFileSync(path.join(SC, 'heist-signup-app.txt'), one + '\n\n=====\n\n' + last);
await b.close(); srv.close();
console.log(fails ? `\n${fails} FAILED` : '\nsign-up post: all clear');
process.exit(fails ? 1 : 0);
