// Render the court QR signs (record + highlights) as A4 posters (~300dpi) and
// 1080x1920 stories.
//   python3.13 build-clips-qr.py && node ops/render-clips-qr.mjs && python3.13 ops/check-clips-qr.py
// Checks: Archivo really DRAWN (measured against the stack falling back), the
// mono face loaded (JetBrains Mono is installed system-wide here, so a width
// probe would pass with nothing embedded), the logo drawn, no text outside the
// margin, cut, or overlapping another block.
import { chromium } from 'playwright';
import path from 'path';

const DIR = path.resolve('brand/clips-qr');
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
let fails = 0;
const say = (ok, m) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${m}`); if (!ok) fails++; };

const JOBS = [['both', 'poster', 1080, 1527, 2.3]];
for (const name of ['record', 'highlights']) for (const k of [['poster', 1080, 1527, 2.3], ['story', 1080, 1920, 1]]) JOBS.push([name, ...k]);
for (const [name, kind, w, h, dsf] of JOBS) {
  const id = `${name}-${kind}`;
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: dsf });
  await p.goto('file://' + path.join(DIR, `${id}.html`));
  await p.evaluate(async () => { await Promise.all([...document.fonts].map(f => f.load().catch(() => {}))); await document.fonts.ready; });
  const r = await p.evaluate(() => {
    const m = (f) => { const s = document.createElement('span'); s.textContent = 'RECORD YOUR GAME 123';
      s.style.cssText = `position:absolute;white-space:nowrap;font-size:80px;font-weight:900;font-stretch:72%;font-family:${f}`;
      document.body.appendChild(s); const v = s.getBoundingClientRect().width; s.remove(); return v; };
    const archivo = Math.abs(m("'Archivo',sans-serif") - m('sans-serif')) > 1;
    const mono = [...document.fonts].some(f => /JetBrains/.test(f.family) && f.status === 'loaded');
    const pad = document.querySelector('.pad').getBoundingClientRect();
    const out = [], boxes = [];
    const walk = document.createTreeWalker(document.querySelector('.pad'), NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const t = walk.currentNode; if (!t.textContent.trim()) continue;
      const rg = document.createRange(); rg.selectNodeContents(t);
      for (const q of rg.getClientRects()) {
        if (q.left < pad.left - 1 || q.right > pad.right + 1 || q.top < pad.top - 1 || q.bottom > pad.bottom + 1) out.push(t.textContent.trim());
        boxes.push({ q, el: t.parentElement.closest('h1,h3,p,.kick,.cta,.foot span,b,.pill,.when,.verb,.what,li span'), s: t.textContent.trim() });
      }
    }
    const clash = [];
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const A = boxes[i], B = boxes[j]; if (A.el === B.el) continue;
      const ox = Math.min(A.q.right, B.q.right) - Math.max(A.q.left, B.q.left), oy = Math.min(A.q.bottom, B.q.bottom) - Math.max(A.q.top, B.q.top);
      if (ox > 2 && oy > 6) clash.push(`${A.s} / ${B.s}`);
    }
    const cut = [...document.querySelectorAll('h1 span, .st h3, .cta, .kick, .pill, .lede, .when, .verb, .what, li span')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent);
    const mark = document.querySelector('.mark');
    return { archivo, mono, out, clash, cut, mark: mark.complete && mark.naturalWidth > 0, qrw: document.querySelector('.qrbox').getBoundingClientRect().width };
  });
  say(r.archivo && r.mono, `${id}: faces drawn (Archivo ${r.archivo}, mono ${r.mono})`);
  say(r.mark, `${id}: club mark drawn`);
  say(!r.out.length, `${id}: nothing outside the margin ${r.out.join(' | ')}`);
  say(!r.clash.length, `${id}: no text overlaps ${r.clash.join(' | ')}`);
  say(!r.cut.length, `${id}: nothing cut ${r.cut.join(' | ')}`);
  await p.screenshot({ path: path.join(DIR, `${id}.png`) });
  console.log(`     brand/clips-qr/${id}.png  qr ${Math.round(r.qrw * dsf)}px`);
  await p.close();
}
await b.close();
console.log(fails ? `\n${fails} FAILED` : '\nrendered');
process.exit(fails ? 1 : 0);
