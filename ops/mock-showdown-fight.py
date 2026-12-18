# -*- coding: utf-8 -*-
"""SHOWDOWN — the players as animated pixel SPRITES on the stage (owner, 18 Dec
2026: "put actual player cutouts on a stage instead of cards", then "easiest
but make it look good"). No new art: each player's Heist portrait is cut out
(ops/heist-cutouts.py, ISNet), the painted name banner cropped, then turned
into a sprite — 84 pixels wide, 40 colours, a 1-pixel black outline, a
dithered fade where it meets the floor — and every move is the whole sprite
moving in STEPPED frames, the way old arcade games did:

  0.2  both pairs walk in · ROUND 1 · FIGHT!
  idle the fighting-game bob, out of phase per player
  3.2  SMASH!  4-2   winners lunge, losers flash white, knockback, shake, bar drops
  4.6  LOB!    4-3   the other way
  6.0  VOLLEY! 5-3
  7.4  VIBORA! 6-3   freeze flash -> losers knocked flying, blink, gone -> K.O.!
  8.8  winners jump twice · WIN plate · the score · TOP OF STAGE A · logo

  python3.13 ops/mock-showdown-fight.py
  PAGE=showdown-fight NAME=showdown-fight node ops/record-showdown-anim.mjs
Every name and score is ILLUSTRATIVE.
"""
import base64
import importlib.util
import io
import json
import os

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ms", os.path.join(HERE, "mock-showdown-screens.py"))
ms = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ms)
SP, R = ms.SP, ms.mp.R
OUTD = os.path.join(SP, "showdown")
DUR = 13.5
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def sprite(name, cells=84, k=7, flip=False):
    im = Image.open(os.path.join(OUTD, "cut", R[name] + ".png")).convert("RGBA")
    im = im.crop((0, 0, im.width, int(im.height * 0.84)))
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 90 else 0).getbbox())
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    h = round(im.height * cells / im.width)
    sm = im.resize((cells, h), Image.LANCZOS)
    a = np.asarray(sm.getchannel("A")) > 110
    rgb = sm.convert("RGB").quantize(40, method=Image.Quantize.MEDIANCUT).convert("RGB")
    arr = np.asarray(rgb).copy()
    # dithered fade over the bottom fifth: the sprite dissolves into the floor
    yy = np.arange(h)[:, None] / h
    fade = np.clip((yy - .80) / .20, 0, 1)
    thr = np.tile(BAYER, (h // 4 + 1, cells // 4 + 1))[:h, :cells]
    a = a & ~(fade > thr)
    am = Image.fromarray((a * 255).astype("uint8"))
    ring = (np.asarray(am.filter(ImageFilter.MaxFilter(3))) > 0) & ~a
    ring &= yy[:, 0][:, None] < .80          # no outline round the dither
    out = np.zeros((h, cells, 4), "uint8")
    out[a, :3] = arr[a]; out[a, 3] = 255
    out[ring] = (8, 4, 20, 255)
    img = Image.fromarray(out).resize((cells * k, h * k), Image.NEAREST)
    b = io.BytesIO(); img.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), cells * k, h * k


L = [("Majdi", 0), ("Nawaf Wahaibi", 1)]           # 1P side
RT = [("Mutaz Zadjali", 0), ("Basil", 1)]          # 2P side, facing left
FLOOR = 1760                                       # where the sprites stand


def fighters():
    out = []
    # back player first (smaller, higher, darker), front player over it
    # centre x, height, extra lift; back player smaller and higher, front player over it
    spots = {("L", 1): (150, 720, 70), ("L", 0): (350, 860, 0), ("R", 1): (950, 720, 70), ("R", 0): (730, 860, 0)}
    for side, team in (("L", L), ("R", RT)):
        for name, i in sorted(team, key=lambda x: -x[1]):
            src, w, h = sprite(name, flip=(side == "R"))
            cx, hh, lift = spots[(side, i)]
            wd = round(w * hh / h)
            wd, hh = (min(wd, 600), round(min(wd, 600) * h / w))
            out.append(f'<div class="fx" data-side="{side}" data-i="{i}" style="left:{cx - wd // 2}px;bottom:{1920 - FLOOR + lift}px;width:{wd}px;height:{hh}px;z-index:{30 if i == 0 else 20}">'
                       f'<div class="shadow"></div><img src="{src}"></div>')
    return "".join(out)


hp, face = ms.hp, ms.face
CSS = ms.CSS + ms.EXTRA + """
body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#000}
#stage{position:relative;width:1080px;height:1920px;overflow:hidden}
.fx{position:absolute;transform-origin:50% 100%}
.fx img{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated}
.fx .shadow{position:absolute;left:12%;right:12%;bottom:-26px;height:52px;border-radius:50%;background:rgba(0,0,0,.55);filter:blur(0)}
.fog{position:absolute;left:0;right:0;top:1560px;height:360px;z-index:40;background:linear-gradient(rgba(40,8,30,0),rgba(40,8,30,.55) 30%,rgba(10,4,30,.95) 80%)}
.hud{position:absolute;left:30px;right:30px;top:60px;z-index:60;display:grid;grid-template-columns:1fr 170px 1fr;gap:14px;align-items:start}
.hud .nmr{display:flex;align-items:center;gap:12px;margin-top:14px;font:22px 'P2P',monospace;text-shadow:3px 3px 0 #000}
.word{position:absolute;z-index:70;font:64px 'P2P',monospace;color:#FFD400;text-shadow:5px 5px 0 #FF3B2F,10px 10px 0 #000;white-space:nowrap}
.hit{position:absolute;z-index:65;width:0;height:0}
.hit i{position:absolute;width:22px;height:22px;background:#fff;box-shadow:0 0 0 6px #FFD400}
.big{position:absolute;left:0;right:0;text-align:center;z-index:80;font-family:'P2P',monospace;color:#FFD400}
"""

sparks = "".join(f'<i data-a="{a}"></i>' for a in range(0, 360, 45))
HTML = f"""
<div id="stage">
  <div class="bgs"><img id="bgimg" src="{ms.STAGE}" style="object-position:50% 100%;filter:brightness(.8) saturate(1.3)"></div>
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(18,10,46,.55),rgba(10,4,30,0) 35%)"></div>
  <div id="world" class="abs" style="inset:0;z-index:10">{fighters()}</div>
  <div class="fog"></div>
  <div class="hud">
    <div>{hp(100, "l")}<div class="nmr y">{face("Majdi", "f1", 64)}{face("Nawaf Wahaibi", "f1", 64)}<span>MAJDI<br>NAWAF</span></div></div>
    <div><div class="badge"><div id="score" style="font-size:44px"><small>COURT 1</small>3-2</div></div>
      <div class="p" style="text-align:center;font-size:15px;margin-top:12px;text-shadow:2px 2px 0 #000">STAGE A</div></div>
    <div>{hp(100, "r", True)}<div class="nmr c" style="justify-content:flex-end"><span style="text-align:right">MUTAZ<br>BASIL</span>{face("Basil", "fc", 64)}{face("Mutaz Zadjali", "fc", 64)}</div></div>
  </div>
  <div class="hit" id="hit">{sparks}</div>
  <div class="word" id="word"></div>
  <div class="big" id="round" style="top:470px;font-size:80px;color:#fff;text-shadow:6px 6px 0 #FF3B2F,12px 12px 0 #000;opacity:0">ROUND 1</div>
  <div class="big" id="fight" style="top:420px;font-size:170px;text-shadow:8px 8px 0 #FF3B2F,16px 16px 0 #000;opacity:0">FIGHT!</div>
  <div class="big" id="ko" style="top:380px;font-size:220px;text-shadow:9px 9px 0 #FF3B2F,18px 18px 0 #000;opacity:0">K.O.!</div>
  <div class="big" id="win" style="top:1640px;font-size:50px;color:#fff;text-shadow:5px 5px 0 #FF3B2F,9px 9px 0 #000;opacity:0">MAJDI &amp; NAWAF WIN</div>
  <div class="big" id="fin" style="top:1720px;font-size:100px;text-shadow:6px 6px 0 #FF3B2F,11px 11px 0 #000;opacity:0">6-3</div>
  <div class="big" id="top" style="top:1850px;font-size:24px;color:#7DFF5A;text-shadow:3px 3px 0 #000;opacity:0">TOP OF STAGE A</div>
  <div id="end" class="abs" style="inset:0;z-index:150;background:rgba(10,4,30,.86);opacity:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:40px">
    <img src="{ms.LOGO}" style="width:760px"><div class="p y" style="font-size:30px;text-shadow:3px 3px 0 #FF3B2F">MON 4 JAN · ROUND 1</div></div>
  <div class="scan" style="z-index:160"></div><div class="crt" style="z-index:161"></div>
  <div id="flash" style="position:absolute;inset:0;z-index:170;background:#fff;opacity:0"></div>
  <div id="black" style="position:absolute;inset:0;z-index:180;background:#000;opacity:1"></div>
  <div class="tag" style="z-index:190">MOCKUP · CUT-OUT SPRITES</div>
</div>"""

JS = r"""
const $=id=>document.getElementById(id), cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), io=(t,a,b)=>cl((t-a)/(b-a));
const eo=x=>1-Math.pow(1-x,3), st=(x,n)=>Math.round(x/n)*n;
const FX=[...document.querySelectorAll('.fx')].map(e=>({e,side:e.dataset.side,i:+e.dataset.i,img:e.querySelector('img'),sh:e.querySelector('.shadow')}));
const POINTS=[[3.2,'L','SMASH!'],[4.6,'R','LOB!'],[6.0,'L','VOLLEY!'],[7.4,'L','VIBORA!']];
const KO=7.4, BOB=[0,-6,-12,-6];
const bars=[...document.querySelectorAll('.hud .hp')];
const setHP=(hp,pct,trail)=>{hp.querySelector('u').style.width=`max(0px,calc(${pct}% - 10px))`;hp.querySelector('s').style.width=`max(0px,calc(${trail}% - 10px))`};
document.querySelectorAll('#hit i').forEach(i=>i.dataset.a=+i.dataset.a);
window.__seek=t=>{
  $('black').style.opacity=1-io(t,0,.4);
  // score
  let a=3,b=2,last=null; POINTS.forEach(p=>{if(t>=p[0]){p[1]=='L'?a++:b++;last=p}});
  $('score').innerHTML='<small>COURT 1</small>'+a+'-'+b;
  // health: games the other side still needs; the trail catches up 0.5s later
  const hpAt=tt=>{let x=3,y=2;POINTS.forEach(p=>{if(tt>=p[0])p[1]=='L'?x++:y++});return[100*(6-y)/6,100*(6-x)/6]};
  const [l,r]=hpAt(t), [lt,rt]=hpAt(t-.5);
  setHP(bars[0],l,Math.max(l,lt)); setHP(bars[1],r,Math.max(r,rt));
  // shake
  let shake=0; POINTS.forEach(p=>{const d=t-p[0]; if(d>=0&&d<.25) shake=Math.round(Math.sin(d*95)*(p[0]==KO?22:12)*(1-d/.25))});
  $('world').style.transform=`translate(${shake}px,${Math.round(shake/2)}px)`;
  $('bgimg').style.transform=`translate(${Math.round(shake/2)}px,0) scale(${1.02+io(t,0,DUR)*.04})`;
  for(const f of FX){
    const dir=f.side=='L'?1:-1;
    let x=0,y=0,rot=0,op=1,white=false;
    // walk in: stepped slide from off-screen
    const w=io(t,.25+f.i*.15,1.15+f.i*.15); x+=st(-(1-eo(w))*700*dir,28);
    // idle bob, 8 fps, out of phase
    y+=BOB[Math.floor(t*8+f.i*2+(f.side=='R'?1:0))%4];
    for(const [h,who] of POINTS){
      const d=t-h; if(d<0||d>.6) continue;
      if(f.side==who){ x+=dir*(d<.08?st(d/.08*60,12):d<.35?60:st((1-(d-.35)/.25)*60,12)) }       // lunge
      else if(h!=KO){ white=d<.067; x-=dir*(d<.1?40:st(40*(1-(d-.1)/.5),8)) }                      // flash + knockback
    }
    if(f.side=='R' && t>=KO){                       // K.O.: knocked flying, blink, gone
      const d=t-KO; white=d<.1;
      const k=eo(io(d,.05,.7)); x+=st(260*k+f.i*60,10); y+=st(-160*Math.sin(Math.PI*Math.min(1,k))+ (k>=1? 0:0),10); rot=st(28*k,7);
      y+=st(io(d,.7,1.1)*220,10);
      op = d>1.0 ? (d>1.9?0:(Math.floor(d*12)%2?1:.15)) : 1;
    }
    if(f.side=='L' && t>=8.8){                      // victory: two hops
      const d=t-8.8, k=d%0.55, n=Math.floor(d/0.55);
      if(n<2) y-=st(Math.sin(Math.PI*k/0.55)*130,10);
    }
    f.e.style.transform=`translate(${x}px,${y}px) rotate(${rot}deg)`;
    f.e.style.opacity=op;
    f.img.style.filter=white?'brightness(2.4) saturate(0)':(f.i?'brightness(.82)':'');
    f.sh.style.transform=`scaleX(${1+Math.min(0,y)/300})`; f.sh.style.opacity=t>=KO&&f.side=='R'?0:1;
  }
  // impact sparks + the word
  const hit=$('hit'), wd=$('word');
  if(last && t-last[0]<.45){
    const d=t-last[0], xs=last[1]=='L'?680:400;
    hit.style.left=xs+'px'; hit.style.top='1150px'; hit.style.opacity=1;
    hit.querySelectorAll('i').forEach(i=>{const a=i.dataset.a*Math.PI/180, r=st(30+d*420,14);
      i.style.transform=`translate(${Math.cos(a)*r-11}px,${Math.sin(a)*r-11}px) scale(${1-d/.45})`});
    const k=io(d,0,.12); wd.textContent=last[2]; wd.style.opacity=1;
    wd.style.left=(last[1]=='L'?560:120)+'px'; wd.style.top=st(760-d*60,6)+'px'; wd.style.transform=`scale(${k<1?1.8-.8*k:1})`;
  } else { hit.style.opacity=0; wd.style.opacity=0 }
  if(last && last[0]==KO && t-KO<.45) wd.style.opacity=0;
  // ROUND / FIGHT
  $('round').style.opacity=t>1.3&&t<2.0?1:0;
  const fg=io(t,2.05,2.25); $('fight').style.opacity=t>=2.05&&t<2.9?1:0; $('fight').style.transform=`scale(${fg<1?3-2*eo(fg):1})`;
  // K.O.
  $('flash').style.opacity=Math.max(t>=KO&&t<KO+.15?.9:0, t>=2.05&&t<2.15?.35:0);
  const kk=io(t,KO+.35,KO+.6); $('ko').style.opacity=t>=KO+.35&&t<11.4?1:0;
  $('ko').style.transform=`scale(${kk<1?3-2*eo(kk):1+Math.max(0,.05*(1-io(t,KO+.6,KO+.9)))})`;
  const pop=(id,a)=>{const k=eo(io(t,a,a+.3)); $(id).style.opacity=k*(1-io(t,11.4,11.6)); $(id).style.transform=`translateY(${st((1-k)*50,10)}px)`};
  pop('win',9.0); pop('fin',9.35); pop('top',9.7);
  $('end').style.opacity=io(t,11.6,12.0);
  $('black').style.opacity=Math.max(1-io(t,0,.4), io(t,13.1,13.5));
};
const DUR=""" + str(DUR) + r""";
window.__dur=DUR;
document.fonts.ready.then(()=>{window.__seek(0);window.__ready=1});
"""

html = "<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>" + HTML + "<script>" + JS + "</script></body></html>"
open(os.path.join(OUTD, "showdown-fight.html"), "w").write(html)
json.dump({"dur": DUR, "bpm": 112, "wav": os.path.join(OUTD, "showdown-fight.wav"),
           "hits": [3.2, 4.6, 6.0], "ko": 7.4, "call": 1.3, "vs": .3, "fight": 2.05},
          open(os.path.join(OUTD, "showdown-fight.cut.json"), "w"))
print("wrote", os.path.join(OUTD, "showdown-fight.html"))
