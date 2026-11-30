// Records build-national-draw-video.py's page frame by frame (window.__seek)
// and muxes it with the Omani score into an H.264 MP4.
//
//   node ops/record-national-draw.mjs          CONTACT=1 for the strip only
//
// Fails on: Archivo not drawn; any text outside the story safe area
// (y 170..1720) or off the frame once a scene has settled; any text clipped by
// its box; two text runs overlapping at a settled frame.
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const SP = process.env.SP || '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const NAME = process.env.NAME || 'national-draw';
const PAGE = path.join(SP, process.env.PAGE || 'national-draw.html');
const OUT = path.join(SP, 'video');
const FR = path.join(OUT, NAME + '-frames');
const FPS = 30;
fs.mkdirSync(OUT, { recursive: true });
fs.rmSync(FR, { recursive: true, force: true }); fs.mkdirSync(FR);

const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto('file://' + PAGE);
await p.waitForFunction(() => window.__ready === true, null, { timeout: 30000 });
const { dur, scenes } = await p.evaluate(() => ({ dur: window.__dur, scenes: window.__scenes }));
let fails = 0;
const say = (ok, m) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${m}`); if (!ok) fails++; };

say(!errs.length, `page errors: ${errs.join(' | ') || 'none'}`);
say(await p.evaluate(() => {
  const w = f => { const c = document.createElement('canvas').getContext('2d'); c.font = f; return c.measureText('FINAL ROUND 2X').width; };
  return Math.abs(w("italic 900 60px 'Archivo', serif") - w('italic 900 60px serif')) > 2;
}), 'Archivo drawn');

// settled frames: just before each cut (and the end)
const settle = scenes.map((s, i) => (i + 1 < scenes.length ? scenes[i + 1] : dur) - 0.4);
for (const [i, t] of settle.entries()) {
  const r = await p.evaluate(t => {
    window.__seek(t);
    const sc = [...document.querySelectorAll('.sc')].find(e => e.style.display !== 'none');
    const leaves = [...sc.querySelectorAll('*')].filter(e => !e.children.length && e.textContent.trim());
    const box = e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); };
    const out = leaves.filter(e => { const r = box(e); return r.top < 170 || r.bottom > 1720 || r.left < 0 || r.right > 1080; })
      .map(e => `${e.textContent.trim().slice(0, 20)}@${Math.round(box(e).top)}-${Math.round(box(e).bottom)}`);
    const clipped = leaves.filter(e => e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0).map(e => e.textContent.trim().slice(0, 24));
    const bx = leaves.map(e => [box(e), e.textContent.trim().slice(0, 18)]);
    const ov = [];
    for (let a = 0; a < bx.length; a++) for (let c = a + 1; c < bx.length; c++) {
      const [x, n1] = bx[a], [y, n2] = bx[c];
      const ox = Math.min(x.right, y.right) - Math.max(x.left, y.left), oy = Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top);
      if (ox > 4 && oy > 14) ov.push(`${n1}/${n2}`);
    }
    return { id: sc.id, out, clipped, ov };
  }, t);
  say(!r.out.length, `${r.id}: inside the safe area ${r.out.join(', ')}`);
  say(!r.clipped.length, `${r.id}: nothing clipped ${r.clipped.join(', ')}`);
  say(!r.ov.length, `${r.id}: no overlaps ${r.ov.slice(0, 4).join(', ')}`);
  await p.screenshot({ path: path.join(OUT, `${NAME}-settled-${i}.png`) });
}

// contact strip of the settled frames
execFileSync('/usr/bin/ffmpeg', ['-y', '-loglevel', 'error', ...settle.flatMap((_, i) => ['-i', path.join(OUT, `${NAME}-settled-${i}.png`)]),
  '-filter_complex', settle.map((_, i) => `[${i}]scale=360:-1[v${i}]`).join(';') + ';' + settle.map((_, i) => `[v${i}]`).join('') + `hstack=inputs=${settle.length}`,
  path.join(OUT, NAME + '-contact.png')]);
console.log('contact ->', path.join(OUT, NAME + '-contact.png'));

if (!process.env.CONTACT && !fails) {
  const n = Math.round(dur * FPS);
  for (let f = 0; f < n; f++) {
    await p.evaluate(t => window.__seek(t), f / FPS);
    await p.screenshot({ path: path.join(FR, `f${String(f).padStart(4, '0')}.png`) });
  }
  const wav = path.join(OUT, NAME + '.wav');
  const mp4 = path.join(OUT, NAME + '.mp4');
  execFileSync('/usr/bin/ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(FR, 'f%04d.png'),
    ...(fs.existsSync(wav) ? ['-i', wav, '-c:a', 'aac', '-b:a', '192k', '-shortest'] : []),
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', mp4]);
  console.log(`video -> ${mp4} (${n} frames, ${(fs.statSync(mp4).size / 1e6).toFixed(1)}MB${fs.existsSync(wav) ? ', with score' : ', SILENT'})`);
}
await b.close();
console.log(fails ? `\n${fails} FAILED` : '\ndraw film: all clear');
process.exit(fails ? 1 : 0);
