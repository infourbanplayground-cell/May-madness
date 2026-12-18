# -*- coding: utf-8 -*-
"""SHOWDOWN — an ANIMATED preview of the big screen (owner, 18 Dec 2026: "make
the animated preview"). 16s, 1080x1920, built from the same boards as
mock-showdown-screens.py, driven by a deterministic window.__seek(t):

  0.0  the wall idle (clock running, FIGHT! tags blinking)
  2.4  Court 1 scores 5-2: the losing pair's health bar drops, damage trail, shake
  4.0  6-2: the bar empties, the screen flashes
  4.7  K.O.! takeover: burst turning, K.O.! slams in, names, the score, TOP OF STAGE A
  9.6  CALL-UP: NEXT ON COURT · COURT 1, both pairs slide in, ROUND 1 ... FIGHT!
 13.0  back to the wall: Court 1 is the new match at 0-0, the ticker has the K.O.

  python3.13 ops/mock-showdown-anim.py            (writes $SP/showdown/showdown-anim.html + cut json)
  node ops/record-showdown-anim.mjs               (frames -> mp4, with the audio)
Every name and score is ILLUSTRATIVE.
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ms", os.path.join(HERE, "mock-showdown-screens.py"))
ms = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ms)
SP = ms.SP
OUTD = os.path.join(SP, "showdown")
DUR = 16.0


def once(s, a, b):
    assert s.count(a) >= 1, a[:60]
    return s.replace(a, b, 1)


# ---- the wall, with hooks -------------------------------------------------
c1 = ms.court(1, "A", ("MAJDI<br>NAWAF", ["Majdi", "Nawaf Wahaibi"]), ("MUTAZ<br>BASIL", ["Mutaz Zadjali", "Basil"]), 4, 2, "FIGHT!", "#FF3B2F")
c1b = ms.court(1, "A", ("SAID<br>FARIS", ["Said Habsi", "Faris Namaani"]), ("ZAK<br>SAIF", ["Zak", "Saif Bahlani"]), 0, 0, "FIGHT!", "#FF3B2F")
W = ms.wall()
W = once(W, c1, f'<div id="c1a">{c1}</div><div id="c1b" style="display:none">{c1b}</div>')
W = once(W, '>18:42</div>', '><span id="clk">18:42</span></div>')
W = once(W, '<div class="p" style="font-size:19px;line-height:1.9"><span class="y">K.O.</span> HASSAN',
         '<div class="p" id="tick" style="font-size:19px;line-height:1.9"><span class="y">K.O.</span> HASSAN')
W = once(W, 'id="sd-wall"', 'id="sd-wall" style="position:absolute;left:0;top:0"')

# ---- the K.O. takeover, with hooks ----------------------------------------
K = ms.ko()
K = once(K, 'id="sd-ko"', 'id="ko" style="position:absolute;left:0;top:0;opacity:0;z-index:100"')
K = once(K, '<img src="', '<img id="koimg" src="')
K = once(K, '<div class="burst"', '<div id="kob" class="burst"')
K = once(K, '<div class="title p" style="top:1100px', '<div id="kot" class="title p" style="top:1100px')
K = once(K, '<div class="p" style="position:absolute;top:1380px', '<div id="kon" class="p" style="position:absolute;top:1380px')
K = once(K, '<div class="p" style="position:absolute;top:1475px', '<div id="kow" class="p" style="position:absolute;top:1475px')
K = once(K, '<div class="abs" style="left:330px;right:330px;top:1545px', '<div id="kos" class="abs" style="left:330px;right:330px;top:1545px')
K = once(K, '<div class="p g" style="position:absolute;top:1780px', '<div id="koe" class="p g" style="position:absolute;top:1780px')
K = K.replace('<div class="tag">MOCKUP · RESULT TAKEOVER</div>', '')

# ---- the call-up -----------------------------------------------------------
face, panel = ms.face, ms.panel
pairL = f'<div class="row" style="gap:16px">{face("Said Habsi", "f1", 190, 40)}{face("Faris Namaani", "f1", 190, 40)}</div>'
pairR = f'<div class="row" style="gap:16px;justify-content:flex-end">{face("Zak", "fc", 190, 40)}{face("Saif Bahlani", "fc", 190, 40)}</div>'
CALL = f"""
<div class="board" id="call" style="position:absolute;left:0;top:0;opacity:0;z-index:110">
  {ms.bg(ms.STAGE, .55, "60% 50%", "rgba(10,40,120,.45)")}
  <div class="abs" id="cband" style="left:-40px;right:-40px;top:250px;height:200px;z-index:5;background:linear-gradient(#5aa8ff,#1d6fe0 50%,#0d3a8e);border-top:10px solid #FFD400;border-bottom:10px solid #FFD400;box-shadow:0 14px 0 #000"></div>
  <div class="title p" id="ct1" style="top:300px;font-size:58px;color:#fff;text-shadow:5px 5px 0 #000">NEXT ON COURT</div>
  <div class="title p" id="ct2" style="top:380px;font-size:34px;text-shadow:4px 4px 0 #000">COURT 1 · STAGE A</div>
  <div class="abs" id="cl" style="left:60px;right:60px;top:620px;z-index:20">{pairL}
    <div class="p y" style="font-size:44px;margin-top:26px;text-shadow:4px 4px 0 #FF3B2F,8px 8px 0 #000">SAID &amp; FARIS</div></div>
  <div class="title p" id="cvs" style="top:1000px;font-size:120px;color:#FF3B2F;text-shadow:6px 6px 0 #fff,12px 12px 0 #000">VS</div>
  <div class="abs" id="cr" style="left:60px;right:60px;top:1180px;z-index:20">{pairR}
    <div class="p c" style="font-size:44px;margin-top:26px;text-align:right;text-shadow:4px 4px 0 #1d6fe0,8px 8px 0 #000">ZAK &amp; SAIF</div></div>
  <div class="title p" id="cround" style="top:1620px;font-size:64px;color:#fff;text-shadow:6px 6px 0 #FF3B2F,12px 12px 0 #000">ROUND 1</div>
  <div class="title p" id="cfight" style="top:1560px;font-size:150px;opacity:0;text-shadow:8px 8px 0 #FF3B2F,16px 16px 0 #000">FIGHT!</div>
  <div class="scan"></div><div class="crt"></div>
</div>"""

FLASH = '<div id="flash" style="position:absolute;inset:0;z-index:200;background:#fff;opacity:0"></div>' \
        '<div id="black" style="position:absolute;inset:0;z-index:210;background:#000;opacity:1"></div>' \
        '<div class="tag" style="z-index:220">MOCKUP · BIG SCREEN</div>'

JS = r"""
const $=id=>document.getElementById(id);
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const io=(t,a,b)=>cl((t-a)/(b-a));
const eo=x=>1-Math.pow(1-x,3);
const back=x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const step=(x,n)=>Math.round(x*n)/n;   // pixel-y motion: quantise
const c1=$('c1a'), hpR=c1.querySelectorAll('.hp')[1], bar=hpR.querySelector('u'), trail=hpR.querySelector('s'), badge=c1.querySelector('.badge>div');
const tags=[...document.querySelectorAll('#sd-wall .tagp')];
const setW=(el,p)=>el.style.width=`max(0px,calc(${p}% - 10px))`;
const HITS=[[2.4,5],[4.0,6]];
window.__seek=t=>{
  $('black').style.opacity=1-io(t,0,.5) + io(t,15.4,16);
  // clock
  $('clk').textContent='18:'+String(42+Math.floor(t/6)).padStart(2,'0');
  tags.forEach((g,i)=>g.style.visibility=(Math.floor(t*2+i)%2)?'visible':'hidden');
  // court 1 hits
  let sa=4; HITS.forEach(([h,v])=>{if(t>=h)sa=v});
  badge.innerHTML='<small>COURT 1</small>'+sa+'-2';
  const target=100*(6-sa)/6;
  let prev=100*(6-4)/6; HITS.forEach(([h,v],i)=>{if(t>=h+.55)prev=100*(6-v)/6});
  setW(bar,target);
  const lastHit=HITS.filter(([h])=>t>=h).pop();
  if(lastHit){const k=io(t,lastHit[0]+.15,lastHit[0]+.55);const from=100*(6-(lastHit[1]-1))/6;setW(trail,from+(target-from)*k);}else setW(trail,target);
  let sh=0,fl=0; HITS.forEach(([h])=>{const d=t-h; if(d>=0&&d<.3){sh=Math.round(Math.sin(d*90)*14*(1-d/.3));fl=Math.max(fl,(1-d/.3)*.5)}});
  c1.style.transform=`translate(${sh}px,${Math.round(sh/3)}px)`;
  badge.style.transform=`scale(${1+fl*.5})`;
  $('flash').style.opacity=Math.max(fl*.25, t>4.0&&t<4.7?(1-io(t,4.0,4.7))*.6:0, t>9.5&&t<9.8?(1-io(t,9.5,9.8))*.5:0);
  // K.O.
  const ko=$('ko'); const kIn=io(t,4.7,4.9), kOut=io(t,9.3,9.6);
  ko.style.opacity=kIn*(1-kOut);
  $('koimg').style.transform=`scale(${1.04+io(t,4.7,9.6)*.08})`;
  $('kob').style.transform=`rotate(${(t-4.7)*14}deg) scale(${.6+eo(io(t,4.8,5.3))*.4})`;
  const ks=io(t,5.1,5.35); $('kot').style.transform=`scale(${ks<1?3-2*eo(ks):1+Math.max(0,.06-(t-5.35))}) translateY(${t<5.4?0:0}px)`;
  $('kot').style.opacity=ks>0?1:0;
  const up=(id,a)=>{const k=eo(io(t,a,a+.35));const e=$(id);e.style.opacity=k;e.style.transform=`translateY(${step((1-k)*60,6)}px)`};
  up('kon',5.6); up('kow',5.85); up('koe',6.6);
  const sp=back(io(t,6.1,6.45)); $('kos').style.opacity=io(t,6.1,6.15); $('kos').style.transform=`scale(${Math.max(0,sp)})`;
  document.querySelectorAll('#ko .spark').forEach((e,i)=>e.style.opacity=(t>5.35&&Math.floor(t*6+i*1.7)%3)?1:0);
  // call-up
  const call=$('call'); call.style.opacity=io(t,9.6,9.8)*(1-io(t,12.8,13.1));
  const bandK=eo(io(t,9.7,10.0)); $('cband').style.transform=`scaleY(${bandK}) rotate(-2deg)`;
  $('ct1').style.opacity=io(t,9.9,10.0); $('ct2').style.opacity=io(t,10.1,10.2);
  $('cl').style.transform=`translateX(${step(-(1-eo(io(t,10.2,10.6)))*1100,10)}px)`;
  $('cr').style.transform=`translateX(${step((1-eo(io(t,10.5,10.9)))*1100,10)}px)`;
  const vs=io(t,10.9,11.1); $('cvs').style.opacity=vs>0?1:0; $('cvs').style.transform=`scale(${vs<1?2.5-1.5*eo(vs):1})`;
  $('cround').style.opacity=t>11.3&&t<12.0?1:0;
  const f=io(t,12.0,12.2); $('cfight').style.opacity=t>=12.0?1:0; $('cfight').style.transform=`scale(${f<1?3-2*eo(f):1})`;
  // back on the wall
  const after=t>=13.0; $('c1a').style.display=after?'none':''; $('c1b').style.display=after?'':'none';
  $('tick').innerHTML=after?'<span class="y">K.O.</span> MAJDI &amp; NAWAF 6-2 &nbsp;<span class="g">NEXT</span> SAID &amp; FARIS v ZAK &amp; SAIF'
     :'<span class="y">K.O.</span> HASSAN &amp; QUSAI 6-1 &nbsp;<span class="g">PERFECT</span> AAMIR &amp; OMER 6-0';
  const nb=c1.parentNode.querySelector('#c1b .pw'); if(nb) nb.style.transform=after?`scale(${1+Math.max(0,.04*(1-io(t,13,13.4)))})`:'';
};
window.__dur=""" + str(DUR) + ";\n"

html = ("<!doctype html><html><head><meta charset='utf-8'><style>" + ms.CSS + ms.EXTRA +
        "body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#000}#stage{position:relative;width:1080px;height:1920px;overflow:hidden}"
        "</style></head><body><div id='stage'>" + W.replace('<div class="tag">MOCKUP · BIG SCREEN</div>', '') + K + CALL + FLASH +
        "</div><script>" + JS + "document.fonts.ready.then(()=>{window.__seek(0);window.__ready=1});</script></body></html>")
open(os.path.join(OUTD, "showdown-anim.html"), "w").write(html)
json.dump({"dur": DUR, "bpm": 112, "wav": os.path.join(OUTD, "showdown-anim.wav"),
           "hits": [2.4, 4.0], "ko": 5.1, "call": 9.9, "vs": 10.9, "fight": 12.0},
          open(os.path.join(OUTD, "showdown-anim.cut.json"), "w"))
print("wrote", os.path.join(OUTD, "showdown-anim.html"))
