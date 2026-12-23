// The painted parts of a night's look: node ops/render-headliners-look-art.mjs <night>   (run by build-headliners-looks.py)
import { chromium } from 'playwright';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
const n = +process.argv[2], O = `brand/headliners/looks/n${n}`, f64 = p => fs.readFileSync(p).toString('base64');
const slabs = (ys, h, id, amp = 60) => `<svg style="position:absolute;inset:0" width="100%" height="100%" viewBox="0 0 1200 ${h}" preserveAspectRatio="none"><filter id="${id}" x="-10%" y="-20%" width="120%" height="140%"><feTurbulence baseFrequency=".03 .11" numOctaves="3" seed="8"/><feDisplacementMap in="SourceGraphic" scale="${amp}"/></filter><g filter="url(#${id})">${ys.map(y => `<path d="M-60 ${y} L1260 ${y - 60} L1260 ${y + 60} L-60 ${y + 130}Z" fill="#E1261C"/>`).join('')}</g></svg>`;
// the front of an amplifier for the sleeve to lean on: just the grille cloth
const amp = `<div style="position:absolute;inset:0;background:#141211 radial-gradient(#231f1c 1px,transparent 1.4px) 0 0/5px 5px"></div>
 <div style="position:absolute;inset:0;box-shadow:inset 0 0 90px #000;background:repeating-linear-gradient(45deg,rgba(255,255,255,.05) 0 2px,transparent 2px 5px),repeating-linear-gradient(-45deg,rgba(255,255,255,.045) 0 2px,transparent 2px 5px),radial-gradient(60% 34% at 50% 28%,#2a2523,#0d0c0b 100%)"></div>`;
const pic = p => fs.existsSync(p) ? `data:image/webp;base64,${f64(p)}` : '', full = 'position:absolute;inset:0;';
const RK = ['#FFE9C2', '#FF9A1F', '#F2541B', '#D81E5B', '#7A1033'], rings = (w, h, cx, cy, r, st, k = 5, bg = '#3B0D1A') => `<svg style="${full}" width="${w}" height="${h}">${bg ? `<rect width="${w}" height="${h}" fill="${bg}"/>` : ''}${Array.from({ length: k }, (_, i) => `<circle cx="${cx}" cy="${cy}" r="${r - i * st}" fill="${RK[i % 5]}"/>`).join('')}</svg>`;
const record = `<svg style="${full}" width="360" height="360" viewBox="0 0 200 200"><circle cx="100" cy="100" r="98" fill="#14060B"/>${[56, 61, 66, 71, 76, 81, 86, 91].map(r => `<circle cx="100" cy="100" r="${r}" fill="none" stroke="#fff" stroke-opacity=".14"/>`).join('')}<path d="M100 100 L168 30 A98 98 0 0 1 190 62Z M100 100 L32 170 A98 98 0 0 1 10 138Z" fill="#fff" opacity=".14"/><circle cx="100" cy="100" r="50" fill="#F2541B"/></svg>`;
// nights 2 and up: plain pictures, saved as they are
const MORE = {
  2: { band: [1200, 270, rings(1200, 270, 1140, 270, 300, 60)], record: [360, 360, record], stage: [832, 1480, rings(832, 1480, 416, 800, 590, 104) + `<div style="position:absolute;left:0;right:0;top:800px;height:680px;background:#3B0D1A"></div>`], sleeve: [800, 800, rings(800, 800, 400, 520, 900, 80, 11)],
    art: [900, 1200, rings(900, 1200, 450, 760, 1040, 82, 13) + `<div style="${full}top:380px;text-align:center;font:212px/1 P;color:#FFE9C2;text-shadow:0 10px 0 #F2541B,0 20px 0 #D81E5B,0 30px 0 #3B0D1A">Groove</div>`] },
  3: { stage: [832, 1480, `<img src="${n === 3 ? pic(`${O}/close.webp`) : ''}" style="${full}width:832px;height:1480px"><div style="${full}background:linear-gradient(rgba(16,6,6,.25),rgba(16,6,6,.62))"></div>`],
    art: [900, 1200, `<img src="${n === 3 ? pic(`${O}/close.webp`) : ''}" style="${full}width:900px;height:1601px;top:-10px"><div style="position:absolute;left:0;right:0;top:26px;text-align:center;font:900 182px/1.2 P;letter-spacing:-.08em;color:#FFF1D8;text-shadow:0 10px 26px rgba(40,0,0,.7)">Hip-hop</div>`] },
  5: { stage: [832, 1480, `<img src="${n === 5 ? pic(`${O}/mixer.webp`) : ''}" style="${full}width:1664px;height:2960px;left:-20px;top:-190px"><div style="${full}background:linear-gradient(rgba(10,16,60,.05),rgba(10,16,60,.5))"></div>`],
    art: [900, 1200, `<img src="${n === 5 ? pic(`${O}/mixer.webp`) : ''}" style="${full}width:1500px;height:2668px;left:-30px;top:120px"><div style="position:absolute;left:0;right:0;top:0;height:330px;background:#1636B4;text-align:center;font:150px/330px P;color:#FFF3E4">Electronic</div>`] },
  6: { stage: [832, 1480, `<img src="${n === 6 ? pic(`${O}/sign.webp`) : ''}" style="${full}width:1248px;height:2220px;left:-208px;top:-20px"><div style="${full}background:rgba(4,20,14,.25)"></div>`],
    art: [900, 1200, `<img src="${n === 6 ? pic(`${O}/sign.webp`) : ''}" style="${full}width:900px;height:1601px"><div style="position:absolute;left:0;right:0;top:480px;text-align:center;font:270px/1.2 P;color:#FFD48A;text-shadow:0 0 40px rgba(255,150,40,.7)">Jazz</div>`] },
  10: { stage: [832, 1480, `<img src="${n === 10 ? pic(`${O}/okbox.webp`) : ''}" style="${full}width:832px;height:1480px"><div style="${full}background:linear-gradient(rgba(20,4,28,0),rgba(20,4,28,.5))"></div>`],
    art: [900, 1200, `<img src="${n === 10 ? pic(`${O}/okbox.webp`) : ''}" style="${full}width:900px;height:1601px"><div style="position:absolute;left:0;right:0;top:470px;text-align:center;font:italic 176px/1.2 P;color:#FFDFA0;text-shadow:0 8px 26px rgba(20,0,30,.8)">Orchestra</div>`] },
  4: { stage: [832, 1480, [0, 1, 2].map(i => `<div style="position:absolute;left:0;top:${i * 500}px;width:832px;height:500px;background:url(${n < 3 ? "" : pic(`${O}/rug.webp`)}) -60px -1412px"></div>`).join('') + `<div style="${full}background:radial-gradient(70% 60% at 45% 35%,transparent,rgba(50,4,4,.5))"></div>`],
    art: [900, 1200, `<img src="${n < 3 ? "" : pic(`${O}/rug.webp`)}" style="${full}width:900px;height:1600px"><div style="position:absolute;left:0;right:0;top:110px;text-align:center;font:210px/1.3 PA;color:#FFDF8A;text-shadow:0 8px 0 #4d0b0c">ليلة خليجية</div><img src="${pic(`${O}/oud.webp`)}" style="position:absolute;left:-170px;top:250px;width:1000px"><img src="${n < 3 ? "" : pic(`${O}/tape2.webp`)}" style="position:absolute;left:330px;top:820px;width:520px;transform:rotate(9deg)"><img src="${n < 3 ? "" : pic(`${O}/tape0.webp`)}" style="position:absolute;left:360px;top:500px;width:520px;transform:rotate(-6deg)">`] } };
const ART = { 1: { stage: [832, 1480, amp], band: [1200, 330, slabs([-20, 50, 110], 330, 'a')],
  art: [1200, 1600, `<div style="position:absolute;inset:0;background:#E9E3D2"></div>${slabs([440, 540, 640, 740, 840, 940], 1600, 'b', 80)}<div style="position:absolute;left:0;right:0;top:520px;text-align:center;font:560px/1 P;color:#0C0B0A;transform:rotate(-7deg);text-shadow:14px 14px 0 #E9E3D2">Rock</div>`] } }[n] || MORE[n];
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const face = { 1: 'ProtestRevolution', 2: 'Shrikhand', 3: 'ArchivoBlackX', 4: 'ArefRuqaa', 5: 'Righteous', 6: 'Limelight', 10: 'BodoniModa-italic' }[n];
for (const [k, [w, h, body]] of Object.entries(ART)) { const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.setContent(`<style>@font-face{font-family:P;src:url(data:font/woff2;base64,${f64(`${O}/${face}.woff2`)})}${n === 4 ? `@font-face{font-family:PA;src:url(data:font/woff2;base64,${f64(`${O}/ArefRuqaa-arabic.woff2`)})}` : ''}*{margin:0}</style>${body}`);
  await p.evaluate(async () => { await document.fonts.load('40px P'); await document.fonts.load('40px PA', 'ل'); await Promise.all([...document.images].map(i => i.decode())); await document.fonts.ready; });
  await p.screenshot({ path: `/tmp/look-n${n}-${k}.png`, omitBackground: true }); await p.close(); }
await b.close();
if (n > 1) { for (const k of Object.keys(ART)) execFileSync('python3.13', ['-c', `from PIL import Image
im=Image.open('/tmp/look-n${n}-${k}.png')
${k === 'art' ? `im.convert('RGB').save('${O}/art.jpg',quality=86)` : `im.save('${O}/${k}.webp',quality=84,method=5)`}`]); process.exit(0); }
execFileSync('python3.13', ['-c', `from PIL import Image
Image.open('/tmp/look-n1-band.png').save('${O}/band.webp',quality=82,method=5)
Image.open('/tmp/look-n1-stage.png').convert('RGB').save('${O}/stage.webp',quality=80,method=5)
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
Image.open('/tmp/look-n1-art.png').convert('RGB').resize((900,1200)).save('${O}/art.jpg',quality=84)`]);
