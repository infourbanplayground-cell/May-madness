// Records one HEADLINERS story film: node ops/record-headliners-stories.mjs 1|2|3|4   (CONTACT=1: twelve frames, no video)
// Fails if type sits off the side or under Instagram's buttons once it has landed, or the last frame is not the approved still.
import { chromium } from 'playwright'; import { spawn, execFileSync } from 'node:child_process'; import fs from 'node:fs';
const SP = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad', n = +process.argv[2], D = 'brand/themes-vol11/headliners/instagram/stories', FPS = 30;
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }), bad = [];
p.on('pageerror', e => bad.push(e.message)); await p.goto(`file://${SP}/headliners-films.html`); const [dur, id] = await p.evaluate(i => window.__go(i), n);
const shot = async (t, o) => { await p.evaluate(t => window.__seek(t), t); return p.screenshot(o); };
if (process.env.CONTACT) { fs.mkdirSync(`${SP}/hlf`, { recursive: true }); for (let i = 0; i < 12; i++) await shot(process.env.AT ? +process.env.AT + i / 15 : dur * i / 11.01, { path: `${SP}/hlf/${n}-${String(i).padStart(2, '0')}.png` }); }
else {
  const f = `${D}/${id}.mp4`, wav = `${SP}/hl-story-${n}.wav`, ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', `${FPS}`, '-c:v', 'mjpeg', '-i', '-', '-i', wav, '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-threads', '1', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f], { stdio: ['pipe', 'inherit', 'inherit'] });
  const N = Math.round(dur * FPS), t0 = Date.now(); for (let i = 0; i < N; i++) { const j = await shot(i / FPS, { type: 'jpeg', quality: 95 }); if (!ff.stdin.write(j)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log(f, execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_name,width,height,duration', '-of', 'csv=p=0', f]).toString().trim().replace(/\n/g, ' | '), `${Math.round((Date.now() - t0) / 1000)}s`);
}
await shot(dur, { path: `${SP}/hlf-last-${n}.png` });
const d = await p.evaluate(async ([a, c]) => { const px = async s => { const i = new Image(); i.src = 'data:image/png;base64,' + s; await i.decode(); const k = document.createElement('canvas'); k.width = 270; k.height = 480; const g = k.getContext('2d'); g.drawImage(i, 0, 0, 270, 480); return g.getImageData(0, 0, 270, 480).data; }; const [x, y] = [await px(a), await px(c)]; let s = 0, m = 0; for (let i = 0; i < x.length; i++) { const e = Math.abs(x[i] - y[i]); s += e; if (e > 60) m++; } return [s / x.length, m / x.length]; }, [fs.readFileSync(`${SP}/hlf-last-${n}.png`).toString('base64'), fs.readFileSync(`${D}/${id}.png`).toString('base64')]);
console.log(`${id}: last frame v still ${d[0].toFixed(2)}, ${(d[1] * 100).toFixed(2)}% changed`); if (d[0] > 1.5 || d[1] > .01) bad.push('the film does not end on the approved still');
await b.close(); if (bad.length) { console.log(bad.join('\n')); process.exit(1); }
