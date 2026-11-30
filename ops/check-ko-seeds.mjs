// The season's top two (S1, S2) are drawn on OPPOSITE halves of a four-group
// knockout (owner, 30 Nov 2026) — run through the app's own BracketTab on the
// live National state.
//
//   ssh urbanpadel 'curl -s localhost:3011/state' > $SC/na-live.json
//   node ops/check-ko-seeds.mjs            (APP=<build> to point at another)
//
// For the night dated NIGHT (default the last one), the group stage is played
// out with S1's and S2's pairs winning their groups, BracketTab seeds the
// quarter-finals, and the harness asserts: the letter crossing still holds
// (every QF is X1 v Y2 of two different groups), the two seeds' pairs are on
// different halves (slots 1-2 feed SF1, 3-4 SF2), and no semi-final can
// replay a group match. Then the same with the seeds MOVED into every pair of
// groups, which is what proves the rule rather than tonight's draw.
import { chromium } from 'playwright';
import fs from 'fs';
import http from 'http';
import path from 'path';

const SC = process.env.SC || '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const app = fs.readFileSync(process.env.APP || 'national-index.html', 'utf8');
const VERSION = fs.readFileSync('national-index.html.version', 'utf8').trim();
const FONTCSS = fs.readFileSync('brand/fonts/fonts.css', 'utf8').replace(/url\(\.\//g, 'url(/fonts/');
let live = JSON.parse(fs.readFileSync(path.join(SC, 'na-live.json'), 'utf8'));
const base = live.state || live;
const night = process.env.NIGHT ? base.sessions.find(s => s.date === process.env.NIGHT) : base.sessions[base.sessions.length - 1];

const srv = http.createServer({ maxHeaderSize: 1 << 20 }, (req, res) => {
  const u = (req.url || '/').split('?')[0];
  if (u === '/version.txt') { res.writeHead(200); return res.end(VERSION); }
  if (u.startsWith('/fonts/')) {
    const f = path.join('brand/fonts', path.basename(u));
    if (fs.existsSync(f)) { res.writeHead(200, { 'Content-Type': 'font/woff2' }); return res.end(fs.readFileSync(f)); }
  }
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); res.end(app);
}).listen(0);
const O = `http://127.0.0.1:${srv.address().port}`;

const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 430, height: 932 } });
await p.route('**/unpkg.com/**', r => {
  const url = r.request().url();
  const f = /babel/.test(url) ? 'babel.js' : /react-dom/.test(url) ? 'react-dom.js' : 'react.js';
  r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') });
});
await p.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: FONTCSS }));
await p.route('**/state', r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, state: base, version: 1 }) }));
await p.route('**/photos', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true,"photos":{}}' }));
await p.route('**/session-photos*', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true,"photos":{}}' }));
await p.route('**/save', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true,"version":2}' }));
await p.route('**/api.savemyplay.com/**', r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"clips":[]}' }));
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(`${O}/`, { waitUntil: 'load' }); await p.waitForTimeout(4000);

let fails = 0;
const say = (ok, m) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${m}`); if (!ok) fails++; };

// who S1 and S2 are, by the app's own engine, on the nights before this one
const seeds = await p.evaluate(({ st, nid }) => {
  const sess = st.sessions.find(s => s.id === nid);
  const prior = st.sessions.filter(s => s.id !== nid && (s.date || '') < sess.date);
  const ids = [...new Set(sess.teams.flatMap(t => [t.p1Id, t.p2Id]))];
  const r = ids.map(pid => ({ pid, pts: calcPlayerStats(pid, prior).totalPts })).sort((a, b) => b.pts - a.pts);
  const team = pid => sess.teams.find(t => t.p1Id === pid || t.p2Id === pid).id;
  const s1 = r[0], s2 = r.find(x => team(x.pid) !== team(s1.pid));
  const nm = id => st.players.find(p => p.id === id).name;
  return { s1: { team: team(s1.pid), name: nm(s1.pid), pts: s1.pts }, s2: { team: team(s2.pid), name: nm(s2.pid), pts: s2.pts } };
}, { st: base, nid: night.id });
console.log(`S1 ${seeds.s1.name} (${seeds.s1.pts}), S2 ${seeds.s2.name} (${seeds.s2.pts})`);

// the night with its group stage played: the seeds' pairs win every match
function played(sess, groupOf) {
  const s = JSON.parse(JSON.stringify(sess));
  if (groupOf) s.teams.forEach(t => { if (groupOf[t.id]) t.group = groupOf[t.id]; });
  const strength = t => t.id === seeds.s1.team || t.id === seeds.s2.team ? 99 : s.teams.indexOf(t);
  s.groupMatches = [];
  for (const g of [...new Set(s.teams.map(t => t.group))]) {
    const ts = s.teams.filter(t => t.group === g);
    for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
      const one = strength(ts[i]) > strength(ts[j]);
      s.groupMatches.push({ id: `m${g}${i}${j}`, team1Id: ts[i].id, team2Id: ts[j].id,
        score: { t1: one ? 6 : 6 - (i + j) % 4 - 1, t2: one ? 6 - (i + j) % 4 - 1 : 6 },
        winner: one ? 'team1' : 'team2', lossType: 'close', resultAt: 1 });
    }
  }
  s.bracket = { qf: [], sf: [], final: null }; delete s.seedSig; s.seedManual = false; s.completed = false;
  return s;
}

async function draw(sess) {
  return p.evaluate(({ sess, st }) => new Promise(res => {
    document.getElementById('root').style.display = 'none';
    document.getElementById('harness')?.remove();
    const host = document.createElement('div'); host.id = 'harness'; document.body.appendChild(host);
    let cur = sess;
    function H() {
      const [s, setS] = React.useState(sess);
      React.useEffect(() => { cur = s; }, [s]);
      return React.createElement(BracketTab, { session: s, state: st, updateSession: fn => setS(prev => fn({ ...prev })),
        isAdmin: true, canScore: true, canUploadPhotos: false });
    }
    ReactDOM.createRoot(host).render(React.createElement(H));
    setTimeout(() => {
      if (!(cur.bracket?.qf || []).length) {   // not auto-seeded: press the organiser's seed button
        const btn = [...host.querySelectorAll('button')].find(x => /seed|draw|generate/i.test(x.textContent));
        if (btn) btn.click();
      }
      setTimeout(() => res(cur), 1200);
    }, 1500);
  }), { sess, st: base });
}

function check(tag, s) {
  const qf = (s.bracket?.qf || []).slice().sort((a, b) => a.slot - b.slot);
  const g = id => s.teams.find(t => t.id === id).group;
  if (qf.length !== 4) return say(false, `${tag}: ${qf.length} quarter-finals drawn`);
  const pairs = qf.map(m => `${g(m.team1Id)}1v${g(m.team2Id)}2`);
  const half = id => { const q = qf.find(m => m.team1Id === id || m.team2Id === id); return q ? (q.slot <= 2 ? 1 : 2) : 0; };
  say(qf.every(m => g(m.team1Id) !== g(m.team2Id) && m.s1 === g(m.team1Id) + '1' && m.s2 === g(m.team2Id) + '2'),
    `${tag}: crosses by letter ${pairs.join(' ')}`);
  say(half(seeds.s1.team) && half(seeds.s2.team) && half(seeds.s1.team) !== half(seeds.s2.team),
    `${tag}: S1 (${g(seeds.s1.team)}) half ${half(seeds.s1.team)}, S2 (${g(seeds.s2.team)}) half ${half(seeds.s2.team)}`);
  const semiGroups = [qf.slice(0, 2), qf.slice(2)].map(h => h.flatMap(m => [g(m.team1Id), g(m.team2Id)]));
  say(semiGroups.every(gs => new Set(gs).size === 4), `${tag}: no semi-final can replay a group match`);
}

check(`tonight as drawn (${night.date})`, await draw(played(night)));

// the seeds moved into every pair of groups: swap whole teams between groups
const G = ['A', 'B', 'C', 'D'];
for (const ga of G) for (const gb of G) {
  if (ga === gb) continue;
  const s = JSON.parse(JSON.stringify(night));
  const t1 = s.teams.find(t => t.id === seeds.s1.team), t2 = s.teams.find(t => t.id === seeds.s2.team);
  const groupOf = {};
  // swap S1 with a team in ga, S2 with a team in gb (never with each other)
  const swap = (seed, g) => { if (seed.group === g) return; const o = s.teams.find(t => t.group === g && t !== t1 && t !== t2 && !groupOf[t.id]);
    groupOf[o.id] = seed.group; groupOf[seed.id] = g; o.group = seed.group; seed.group = g; };
  swap(t1, ga); swap(t2, gb);
  const sess = JSON.parse(JSON.stringify(night));
  const gm = Object.fromEntries(s.teams.map(t => [t.id, t.group]));
  check(`S1 in ${ga}, S2 in ${gb}`, await draw(played(sess, gm)));
}

say(!errs.length, `page errors: ${errs.slice(0, 2).join(' | ') || 'none'}`);
await b.close(); srv.close();
console.log(fails ? `\n${fails} FAILED` : '\nko seeds: all clear');
process.exit(fails ? 1 : 0);
