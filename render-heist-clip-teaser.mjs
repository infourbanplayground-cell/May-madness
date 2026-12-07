// Renders build-heist-clip-teaser.py's overlay page frame by frame on a
// transparent ground, checks it, then lays it over the cut picture with the
// score: <scratch>/video/heist-clip-teaser.mp4.
//
// Checks (fail = exit 1): Archivo really drawn (measured against the stack
// falling back); every visible text run inside the frame with a 40px side
// margin and inside Instagram's story-safe band (170..1720); no visible run
// cut by its own box (scrollWidth); no two visible text blocks overlapping.
//   node render-heist-clip-teaser.mjs
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const SP = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const WORK = path.join(SP, 'clip-teaser');
const FR = path.join(WORK, 'frames');
const NAME = process.env.NAME || 'heist-clip-teaser';
const FPS = 30, DUR = 19.5, N = Math.round(DUR * FPS);
fs.rmSync(FR, { recursive: true, force: true }); fs.mkdirSync(FR, { recursive: true });

const browser = await chromium.launch({ executablePath: process.env.PW_CHROMIUM || '/opt/pw-browsers/chromium' });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
await page.goto('file://' + path.join(WORK, 'overlay.html'));
await page.evaluate(() => window.__ready);

const fails = [];
const face = await page.evaluate(() => {
  const m = (fam) => { const s = document.createElement('span'); s.style.cssText = `position:absolute;font:900 80px ${fam};font-variation-settings:'wdth' 72,'wght' 900;white-space:nowrap`; s.textContent = 'THE RECON 6–5'; document.body.appendChild(s); const w = s.getBoundingClientRect().width; s.remove(); return w; };
  return { archivo: m("'Archivo',sans-serif"), fallback: m('sans-serif') };
});
if (Math.abs(face.archivo - face.fallback) < 1) fails.push('FONT NOT LOADED: Archivo');

const checkAt = async (t) => page.evaluate((t) => {
  window.__seek(t);
  const out = [];
  const blocks = [...document.querySelectorAll('.blk')].filter(b => +getComputedStyle(b).opacity > 0.95);
  const boxes = [];
  for (const b of blocks) {
    for (const el of b.querySelectorAll('*')) {
      if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
      const r = document.createRange(); r.selectNodeContents(el);
      for (const q of r.getClientRects()) {
        if (q.left < 40 || q.right > 1040) out.push(`${t}s "${el.textContent.trim()}" runs off the side (${Math.round(q.left)}..${Math.round(q.right)})`);
        if (q.top < 170 || q.bottom > 1720) out.push(`${t}s "${el.textContent.trim()}" outside the story-safe band (${Math.round(q.top)}..${Math.round(q.bottom)})`);
      }
      if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).display !== 'inline') out.push(`${t}s "${el.textContent.trim()}" cut by its box`);
    }
    const r = b.getBoundingClientRect(); boxes.push([b.id || b.className, r]);
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, p] = boxes[i], [c, q] = boxes[j];
    if (p.left < q.right && q.left < p.right && p.top < q.bottom - 8 && q.top < p.bottom - 8) out.push(`${t}s ${a} overlaps ${c}`);
  }
  return out;
}, t);
for (const t of [1.5, 4, 6, 7.8, 9, 10, 11, 12, 14, 16, 18, 19.3]) fails.push(...await checkAt(t));

for (let i = 0; i < N; i++) {
  await page.evaluate((t) => window.__seek(t), i / FPS);
  await page.screenshot({ path: path.join(FR, String(i).padStart(4, '0') + '.png'), omitBackground: true });
}
await browser.close();

if (fails.length) { console.log(fails.join('\n')); process.exit(1); }

const OUT = path.join(SP, 'video', NAME + '.mp4');
const WAV = path.join(SP, 'video', 'heist-clip-teaser.wav');
execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', path.join(WORK, 'base.mp4'), '-framerate', String(FPS),
  '-i', path.join(FR, '%04d.png'), '-i', WAV, '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]',
  '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k',
  '-shortest', '-movflags', '+faststart', OUT], { stdio: 'inherit' });
const sz = fs.statSync(OUT).size;
console.log(`${path.basename(OUT)}  1080x1920  ${FPS}fps  ${DUR}s  ${(sz / 1048576).toFixed(1)}MB\n  Archivo drawn · nothing off the frame or out of the safe band · no overlaps`);
