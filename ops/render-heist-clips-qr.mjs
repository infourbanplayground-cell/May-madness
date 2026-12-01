// Render the clips QR sign: poster (A4 portrait, ~300dpi) and story (1080x1920).
//   python3.13 build-heist-clips-qr.py && node ops/render-heist-clips-qr.mjs
// Then ops/check-heist-clips-qr.py DECODES the code out of each PNG and packs
// the A4 PDF — a sign that looks right and does not scan is the only failure
// that matters here.
import { chromium } from 'playwright';
import path from 'path';

const DIR = path.resolve('brand/heist/clips-qr');
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
let fails = 0;
const say = (ok, m) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${m}`); if (!ok) fails++; };

for (const [kind, w, h, dsf] of [['poster', 1080, 1527, 2.3], ['story', 1080, 1920, 1]]) {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: dsf });
  await p.goto('file://' + path.join(DIR, `${kind}.html`));
  await p.evaluate(async () => { await Promise.all([...document.fonts].map(f => f.load().catch(() => {}))); await document.fonts.ready; });
  const r = await p.evaluate(() => {
    // a face is DRAWN only if a probe in it measures differently from the
    // same stack with the face removed
    const probe = (fam, fb, extra = '') => {
      const m = (f) => { const s = document.createElement('span'); s.textContent = 'WATCH YOUR CLIPS 123';
        s.style.cssText = `position:absolute;white-space:nowrap;font-size:80px;font-family:${f};${extra}`; document.body.appendChild(s);
        const v = s.getBoundingClientRect().width; s.remove(); return v; };
      return Math.abs(m(`'${fam}',${fb}`) - m(fb)) > 1;
    };
    const fonts = { Archivo: probe('Archivo', 'sans-serif', "font-weight:900;font-variation-settings:'wdth' 72,'wght' 900"), Barlow: probe('Barlow', 'sans-serif', 'font-weight:800') };
    const pad = document.querySelector('.pad').getBoundingClientRect();
    const out = [], boxes = [];
    const walk = document.createTreeWalker(document.querySelector('.pad'), NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const t = walk.currentNode; if (!t.textContent.trim()) continue;
      const rg = document.createRange(); rg.selectNodeContents(t);
      for (const q of rg.getClientRects()) {
        if (q.left < pad.left - 1 || q.right > pad.right + 1 || q.top < pad.top - 1 || q.bottom > pad.bottom + 1) out.push(t.textContent.trim());
        boxes.push({ q, el: t.parentElement.closest('h1,h3,p,.kick,.scan,.foot,b'), s: t.textContent.trim() });
      }
    }
    const clash = [];
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const A = boxes[i], B = boxes[j]; if (A.el === B.el) continue;
      const ox = Math.min(A.q.right, B.q.right) - Math.max(A.q.left, B.q.left), oy = Math.min(A.q.bottom, B.q.bottom) - Math.max(A.q.top, B.q.top);
      if (ox > 2 && oy > 6) clash.push(`${A.s} / ${B.s}`);
    }
    const cut = [...document.querySelectorAll('h1 span, .st h3, .scan, .kick, .foot')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent);
    const qr = document.querySelector('.qrbox').getBoundingClientRect(), logo = document.querySelector('.logo');
    return { fonts, out, clash, cut, qrw: qr.width, logo: logo.complete && logo.naturalWidth > 0, foot: document.querySelector('.foot').getBoundingClientRect().bottom, padB: pad.bottom };
  });
  say(r.fonts.Archivo && r.fonts.Barlow, `${kind}: faces drawn ${JSON.stringify(r.fonts)}`);
  say(r.logo, `${kind}: logo drawn`);
  say(!r.out.length, `${kind}: nothing outside the margin ${r.out.join(' | ')}`);
  say(!r.clash.length, `${kind}: no text overlaps ${r.clash.join(' | ')}`);
  say(!r.cut.length, `${kind}: nothing cut ${r.cut.join(' | ')}`);
  const file = path.join(DIR, `clips-qr-${kind}.png`);
  await p.screenshot({ path: file });
  console.log(`     ${path.relative(process.cwd(), file)}  qr ${Math.round(r.qrw * dsf)}px  foot ${Math.round(r.foot)} / margin ${Math.round(r.padB)}`);
  await p.close();
}
await b.close();
console.log(fails ? `\n${fails} FAILED` : '\nrendered — now: python3.13 ops/check-heist-clips-qr.py');
process.exit(fails ? 1 : 0);
