// Render a titles page (window.__seek(t), transparent background) to a PNG
// sequence with alpha, for ffmpeg to overlay on real video.
//   node ops/render-overlay-frames.mjs <page.html> <out dir> <fps> <duration>
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';

const [page, out, fps = '30', dur] = process.argv.slice(2);
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto('file://' + path.resolve(page));
await p.waitForFunction(() => window.__ready === true, { timeout: 20000 });
const n = Math.ceil(parseFloat(dur) * parseInt(fps, 10));
for (let i = 0; i < n; i++) {
  await p.evaluate((t) => window.__seek(t), i / parseInt(fps, 10));
  await p.screenshot({ path: path.join(out, `f${String(i).padStart(5, '0')}.png`), omitBackground: true });
}
await b.close();
console.log(`${n} frames -> ${out}`);
