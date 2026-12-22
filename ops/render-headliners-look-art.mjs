// The painted parts of a night's look: node ops/render-headliners-look-art.mjs <night>   (run by build-headliners-looks.py)
import { chromium } from 'playwright';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
const n = +process.argv[2], O = `brand/headliners/looks/n${n}`, f64 = p => fs.readFileSync(p).toString('base64');
const slabs = (ys, h, id, amp = 60) => `<svg style="position:absolute;inset:0" width="100%" height="100%" viewBox="0 0 1200 ${h}" preserveAspectRatio="none"><filter id="${id}" x="-10%" y="-20%" width="120%" height="140%"><feTurbulence baseFrequency=".03 .11" numOctaves="3" seed="8"/><feDisplacementMap in="SourceGraphic" scale="${amp}"/></filter><g filter="url(#${id})">${ys.map(y => `<path d="M-60 ${y} L1260 ${y - 60} L1260 ${y + 60} L-60 ${y + 130}Z" fill="#E1261C"/>`).join('')}</g></svg>`;
const ART = { 1: { band: [1200, 330, slabs([-20, 50, 110], 330, 'a')],
  art: [1200, 1600, `<div style="position:absolute;inset:0;background:#E9E3D2"></div>${slabs([440, 540, 640, 740, 840, 940], 1600, 'b', 80)}<div style="position:absolute;left:0;right:0;top:520px;text-align:center;font:560px/1 P;color:#0C0B0A;transform:rotate(-7deg);text-shadow:14px 14px 0 #E9E3D2">Rock</div>`] } }[n];
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const face = { 1: 'ProtestRevolution' }[n];
for (const [k, [w, h, body]] of Object.entries(ART)) { const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.setContent(`<style>@font-face{font-family:P;src:url(data:font/woff2;base64,${f64(`${O}/${face}.woff2`)})}*{margin:0}</style>${body}`);
  await p.evaluate(async () => { await document.fonts.load('40px P'); await document.fonts.ready; });
  await p.screenshot({ path: `/tmp/look-${k}.png`, omitBackground: true }); await p.close(); }
await b.close();
execFileSync('python3.13', ['-c', `from PIL import Image
Image.open('/tmp/look-band.png').save('${O}/band.webp',quality=82,method=5)
Image.open('/tmp/look-art.png').convert('RGB').resize((900,1200)).save('${O}/art.jpg',quality=84)`]);
