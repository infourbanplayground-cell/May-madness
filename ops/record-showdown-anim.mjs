// Records ops/mock-showdown-anim.py's page frame by frame (window.__seek) and
// encodes it with the audio from ops/mock-showdown-anim-audio.py.
//   node ops/record-showdown-anim.mjs            -> brand/themes-vol11/pixel/showdown-bigscreen.mp4
//   PEEK=2.6,5.4,11 node ops/record-showdown-anim.mjs   -> stills only, in $SP/showdown/peek-*.png
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
const SP = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad/showdown';
const PAGE = process.env.PAGE || 'showdown-anim';
const OUT = process.env.OUT || path.join(process.cwd(), 'brand', 'themes-vol11', 'pixel', (process.env.NAME || 'showdown-bigscreen') + '.mp4');
const FPS = 30;
const b = await chromium.launch({ executablePath: process.env.PW_CHROMIUM || '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto('file://' + path.join(SP, PAGE + '.html'));
await p.waitForFunction(() => window.__ready === 1);
const err = [];
p.on('pageerror', e => err.push(String(e)));
if (process.env.PEEK) {
  for (const t of process.env.PEEK.split(',').map(Number)) {
    await p.evaluate(t => window.__seek(t), t);
    await p.screenshot({ path: path.join(SP, `peek-${t}.png`) });
  }
  await b.close();
  if (err.length) { console.log(err.join('\n')); process.exit(1); }
  console.log('peeks written'); process.exit(0);
}
const dur = await p.evaluate(() => window.__dur);
const wav = path.join(SP, PAGE + '.wav');
const args = ['-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-'];
if (fs.existsSync(wav)) args.push('-i', wav);
args.push('-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium');
if (fs.existsSync(wav)) args.push('-c:a', 'aac', '-b:a', '160k', '-shortest');
args.push('-movflags', '+faststart', OUT);
const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'ignore', 'inherit'] });
const n = Math.round(dur * FPS);
for (let i = 0; i < n; i++) {
  await p.evaluate(t => window.__seek(t), i / FPS);
  const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
}
ff.stdin.end();
await new Promise(r => ff.on('close', r));
await b.close();
if (err.length) { console.log(err.join('\n')); process.exit(1); }
console.log('wrote', OUT, n, 'frames');
