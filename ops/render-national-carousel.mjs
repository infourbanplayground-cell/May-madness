// Renders build-national-podium-carousel.py's six slides to
// brand/national/posts/carousel/slide-N.png at 1080x1350.
// Fails if Archivo is not drawn, if any text is clipped by its box, or if any
// text runs outside its slide's 64px margin.
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';

const SP = process.env.SP || '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const OUT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../brand/national/posts/carousel');
fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 1120, height: 1400 }, deviceScaleFactor: 1 });
await p.goto('file://' + path.join(SP, 'national-carousel.html'));
await p.evaluate(() => Promise.all([...document.fonts].map(f => f.load().catch(() => null))));
await p.evaluate(() => document.fonts.ready);
let fails = 0;
const say = (ok, m) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${m}`); if (!ok) fails++; };
say(await p.evaluate(() => {
  const w = f => { const c = document.createElement('canvas').getContext('2d'); c.font = f; return c.measureText('THE FINAL TABLE').width; };
  return Math.abs(w("italic 900 60px 'Archivo', serif") - w('italic 900 60px serif')) > 2;
}), 'Archivo drawn');
const ids = await p.evaluate(() => [...document.querySelectorAll('.slide')].map(s => s.id));
for (const id of ids) {
  const r = await p.evaluate(id => {
    const s = document.getElementById(id), sb = s.getBoundingClientRect();
    const leaves = [...s.querySelectorAll('*')].filter(e => !e.children.length && e.textContent.trim() && !e.closest('[aria-hidden]'));
    const clipped = leaves.filter(e => e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0).map(e => e.textContent.trim());
    const out = leaves.filter(e => { const g = document.createRange(); g.selectNodeContents(e); const r = g.getBoundingClientRect();
      return r.left < sb.left + 64 || r.right > sb.right - 64 || r.top < sb.top + 60 || r.bottom > sb.bottom - 60; }).map(e => e.textContent.trim());
    const imgs = [...s.querySelectorAll('img')].every(i => i.complete && i.naturalWidth);
    return { clipped, out, imgs };
  }, id);
  say(!r.clipped.length && !r.out.length && r.imgs, `${id}: ${[...r.clipped.map(x => 'clipped ' + x), ...r.out.map(x => 'outside margin ' + x)].join(', ') || 'clean'}${r.imgs ? '' : ' IMAGE MISSING'}`);
  await (await p.$('#' + id)).screenshot({ path: path.join(OUT, `${id}.png`) });
}
await b.close();
console.log(fails ? `\n${fails} FAILED` : `\ncarousel -> ${OUT}`);
process.exit(fails ? 1 : 0);
