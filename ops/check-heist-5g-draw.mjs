// The five-group draw (mhFiveGroupDraw), lifted out of the BUILT page and fed
// random group tables: no play-off and no quarter-final may ever be a rematch
// of a group match, and when the seeded draw has no rematch it is the one used.
//   node ops/check-heist-5g-draw.mjs [n]
import fs from 'fs';
const src = fs.readFileSync(new URL('../heist-index.html', import.meta.url), 'utf8');
const grab = name => { const i = src.indexOf(`function ${name}(`); const j = src.indexOf('\nfunction ', i + 10); return src.slice(i, j); };
const draw = new Function(grab('compareThirds') + grab('mhFiveGroupDraw') + 'return mhFiveGroupDraw;')();
const N = +(process.argv[2] || 20000); let bad = 0, seededUsed = 0, seededClean = 0, split = 0;
const rnd = n => Math.floor(Math.random() * n);
for (let k = 0; k < N; k++) {
  const G = 'ABCDE'.split('');
  const mk = (g, r) => ({ id: g + r, group: g, seed: g + r, wins: r === 1 ? 2 + rnd(2) : 1 + rnd(2), gd: rnd(15) - 3, gf: 8 + rnd(12) });
  const W = G.map(g => mk(g, 1)), R = G.map(g => mk(g, 2));
  const d = draw(W, R);
  const fail = m => { bad++; if (bad < 5) console.log('FAIL', m, JSON.stringify(d.qf.map(([a, b]) => [a.id, b.po ? 'PO' + b.po : b.id]))); };
  if (!d) { fail('no draw'); continue; }
  d.po.forEach(([x, y]) => { if (x.group === y.group) fail('play-off rematch'); });
  d.qf.forEach(([a, b]) => {
    if (b.po) { if (d.po[b.po - 1].some(x => x.group === a.group)) fail('QF v play-off rematch'); }
    else if (a.group === b.group) fail('QF rematch');
  });
  const ids = [...d.po.flat(), ...d.qf.flatMap(([a, b]) => b.po ? [a] : [a, b])].map(x => x.id);
  if (new Set(ids).size !== 10) fail('a team twice or missing');
  // the seeded draw, when it has no rematch, must be what was chosen
  const Ws = W.slice().sort((a, b) => b.wins - a.wins || b.gd - a.gd || b.gf - a.gf), Rs = R.slice().sort((a, b) => b.wins - a.wins || b.gd - a.gd || b.gf - a.gf);
  const sp = [[Rs[1], Rs[4]], [Rs[2], Rs[3]]];
  const clean = !sp[0].some(x => x.group === Ws[0].group) && !sp[1].some(x => x.group === Ws[1].group) && Rs[0].group !== Ws[2].group;
  const used = d.qf[0][0] === Ws[0] && d.qf[1][0] === Ws[3] && d.qf[2][0] === Ws[2] && d.qf[3][0] === Ws[1] && d.po[0][0] === Rs[1] && d.po[0][1] === Rs[4];
  if (clean) { seededClean++; if (used) seededUsed++; else fail('seeded draw was clean but not used'); }
  const half1 = [d.qf[0][0], d.qf[1][0], d.qf[1][1]];
  if (half1.includes(Ws[0]) !== half1.includes(Ws[1])) split++;
}
console.log(`${N} tables: ${bad} faults; seeded draw clean in ${seededClean}, used in ${seededUsed}; top two winners split in ${split}`);
process.exit(bad ? 1 : 0);
