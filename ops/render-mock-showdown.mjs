// Renders ops/mock-showdown.py's three boards to PNG and checks that the
// display face was really drawn and that no text runs off its board.
import { chromium } from 'playwright';
import path from 'node:path';
import fs from 'node:fs';
const SP = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad/showdown';
const OUT = process.env.OUT || path.join(process.cwd(), 'brand', 'showdown', 'mockup');
fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ executablePath: process.env.PW_CHROMIUM || '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto('file://' + path.join(SP, 'showdown-mock.html'));
await p.evaluate(() => document.fonts.ready);
const bad = await p.evaluate((FACE) => {
  const m = f => { const s = document.createElement('span'); s.style.cssText = `position:absolute;font:italic 900 80px ${f};font-variation-settings:'wdth' 125,'wght' 900`; s.textContent = 'SHOWDOWN'; document.body.appendChild(s); const w = s.getBoundingClientRect().width; s.remove(); return w; };
  const out = [];
  if (Math.abs(m(`'${FACE}',serif`) - m('serif')) < 1) out.push(FACE + ' not drawn');
  for (const bd of document.querySelectorAll('.board')) {
    const B = bd.getBoundingClientRect();
    for (const el of bd.querySelectorAll('*')) {
      if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
      if (el.closest('.tag')) continue;
      const r = document.createRange(); r.selectNodeContents(el);
      for (const q of r.getClientRects()) if (q.left < B.left + 20 || q.right > B.right - 20) out.push(`${bd.id}: "${el.textContent.trim()}" off the side`);
    }
  }
  return out;
}, process.env.FACE || 'Archivo');
for (const id of (process.env.IDS || 'poster,card,vs').split(',')) await p.locator('#' + id).screenshot({ path: path.join(OUT, (process.env.IDS ? '' : 'showdown-') + id + '.png') });
await b.close();
if (bad.length) { console.log(bad.join('\n')); process.exit(1); }
console.log('wrote', OUT, `· ${process.env.FACE || 'Archivo'} drawn · nothing off the board`);
