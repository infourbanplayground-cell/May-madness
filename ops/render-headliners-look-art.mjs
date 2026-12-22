// The painted parts of a night's look: node ops/render-headliners-look-art.mjs <night>   (run by build-headliners-looks.py)
import { chromium } from 'playwright';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
const n = +process.argv[2], O = `brand/headliners/looks/n${n}`, f64 = p => fs.readFileSync(p).toString('base64');
const slabs = (ys, h, id, amp = 60) => `<svg style="position:absolute;inset:0" width="100%" height="100%" viewBox="0 0 1200 ${h}" preserveAspectRatio="none"><filter id="${id}" x="-10%" y="-20%" width="120%" height="140%"><feTurbulence baseFrequency=".03 .11" numOctaves="3" seed="8"/><feDisplacementMap in="SourceGraphic" scale="${amp}"/></filter><g filter="url(#${id})">${ys.map(y => `<path d="M-60 ${y} L1260 ${y - 60} L1260 ${y + 60} L-60 ${y + 130}Z" fill="#E1261C"/>`).join('')}</g></svg>`;
// the front of an amplifier for the sleeve to lean on: just the grille cloth
const amp = `<div style="position:absolute;inset:0;background:#141211 radial-gradient(#231f1c 1px,transparent 1.4px) 0 0/5px 5px"></div>
 <div style="position:absolute;inset:0;box-shadow:inset 0 0 90px #000;background:repeating-linear-gradient(45deg,rgba(255,255,255,.05) 0 2px,transparent 2px 5px),repeating-linear-gradient(-45deg,rgba(255,255,255,.045) 0 2px,transparent 2px 5px),radial-gradient(60% 34% at 50% 28%,#2a2523,#0d0c0b 100%)"></div>`;
const ART = { 1: { stage: [832, 1480, amp], band: [1200, 330, slabs([-20, 50, 110], 330, 'a')],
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
Image.open('/tmp/look-stage.png').convert('RGB').save('${O}/stage.webp',quality=80,method=5)
import numpy as np
from PIL import ImageFilter
# photocopied paper: folds, creases and toner specks
r=np.random.default_rng(7);W,H=832,1480
base=np.array([233,227,210],float)[None,None]*np.ones((H,W,1))
n=np.asarray(Image.fromarray((r.random((H//6,W//6))*255).astype('uint8')).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)),float)/255-.5
cr=np.zeros((H,W))
yy,xx=np.mgrid[0:H,0:W]
for _ in range(26):
  a=r.uniform(0,np.pi);d=(xx-r.uniform(0,W))*np.cos(a)+(yy-r.uniform(0,H))*np.sin(a);l=np.exp(-((xx-r.uniform(0,W))**2+(yy-r.uniform(0,H))**2)/(2*r.uniform(120,330)**2));cr+=l*np.sign(d)*np.exp(-abs(d)/r.uniform(6,40))*r.uniform(4,11)
for q in (H*.5,): cr+=-13*np.exp(-abs(yy-q)/2.2)+6*np.exp(-abs(yy-q-5)/4)
cr+=-11*np.exp(-abs(xx-W*.5)/2)+5*np.exp(-abs(xx-W*.5-5)/4)
o=base+n[...,None]*16+cr[...,None]
sp=(r.random((H,W))>.9996)*r.uniform(.25,1,(H,W));sp=np.asarray(Image.fromarray((sp*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.7)),float)/255*2.4
o=o*(1-np.clip(sp[...,None],0,1)*.6)
Image.fromarray(np.clip(o,0,255).astype('uint8')).save('${O}/paper.webp',quality=72,method=5)
Image.open('/tmp/look-art.png').convert('RGB').resize((900,1200)).save('${O}/art.jpg',quality=84)`]);
