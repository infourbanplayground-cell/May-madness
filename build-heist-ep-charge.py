# -*- coding: utf-8 -*-
"""Muscat Heist — THEY'RE ALL COMING, a next-episode teaser, 1080x1920, 16s.

The owner, 5 Dec 2026: "more players intensely coming — let's create a new
one". Night one's champions hold the score; every other player from that night
charges down the path between the courts at the camera — one, then faster,
then a stampede — and stops as a wall. The motion is the PLAYERS (real
cut-outs, ops/heist-cutouts.py), never a pulse on the pictures: the
backgrounds only drift.

   0.0  the score       the champions, gold-lit in the locker room
   3.0  the warning     NOW EVERYONE'S COMING, the empty path
   4.3  the charge      30 players at the camera, accelerating; a counter
  11.0  the standoff    the wall: N CHALLENGERS. ONE SCORE.
  13.1  the ask         (silence just before) the date, COME TAKE IT

  STATE=<state.json> CUTS=<dir> python3.13 build-heist-ep-charge.py
  CUT=$SP/heist-ep-charge.cut.json python3.13 build-heist-charge-audio.py
  PAGE=heist-ep-charge.html NAME=heist-ep02-charge WAV=heist-ep-charge.wav node record-heist-video.mjs
"""
import base64
import datetime
import html
import io
import json
import os
import random
import sys

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "heist-ep-charge.html")
CUTJ = os.path.join(SP, "heist-ep-charge.cut.json")
W, H = 1080, 1920
DUR = 16.0
SCENES = [0.0, 3.0, 4.3, 11.0, 13.1]
C0, C1 = 4.3, 10.7          # the charge: first and last arrival
LIFE = 1.05                 # an arrival's run from the horizon past the camera
STOP = 12.95


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def pic(path, w=1300):
    im = Image.open(path).convert("RGB")
    im.thumbnail((w, w * 2))
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def cut(path, w):
    im = Image.open(path).convert("RGBA")
    im = im.crop((0, 0, im.width, int(im.height * 0.88)))
    a = im.getchannel("A").point(lambda v: 0 if v < 24 else min(255, int((v - 24) * 255 / 200)))
    fade = Image.linear_gradient("L").resize((im.width, im.height))
    fade = fade.point(lambda v: 255 if v < 255 * 0.72 else int(255 * (1 - (v / 255 - 0.72) / 0.28)))
    im.putalpha(ImageChops.multiply(a, fade))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=84)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def first(name):
    w = (name or "?").split()
    return w[0] if len(w) == 1 or len(w[0]) > 3 else " ".join(w[:2])


def main():
    S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
    st = json.load(open(os.environ.get("STATE") or os.path.join(SP, "he-ep2.json")))
    st = st.get("state", st)
    cdir = os.environ.get("CUTS") or os.path.join(SP, "ep02", "cut")
    today = datetime.date.today().isoformat()
    nights = S["nights"]
    k = nights.index(os.environ["NEXT"]) if os.environ.get("NEXT") else next(
        (i for i, d in enumerate(nights) if d > today), None)
    if not k:
        raise SystemExit("no played night to tease the next one from")
    nxt, prev = nights[k], nights[k - 1]
    ep, pep = S["episodes"][k], S["episodes"][k - 1]
    mdir = os.path.join(HERE, "brand", "heist", "nights", "ep02", "movie")
    sess = next(s for s in st["sessions"] if s["date"] == prev)
    f = (sess.get("bracket") or {}).get("final") or {}
    if not f.get("winner"):
        raise SystemExit(f"{prev}'s final has no winner yet")
    by = {p["id"]: p for p in st["players"]}
    nm = lambda pid: (by.get(pid) or {}).get("name", "?")
    ct = next(t for t in sess["teams"] if t["id"] == (f["team1Id"] if f["winner"] == "team1" else f["team2Id"]))
    champs = [ct["p1Id"], ct["p2Id"]]
    others = [pid for t in sess["teams"] for pid in (t["p1Id"], t["p2Id"]) if pid not in champs]
    miss = [nm(p) for p in champs + others if not os.path.exists(os.path.join(cdir, p + ".png"))]
    if miss:
        raise SystemExit("no cut-out for " + ", ".join(miss))
    rng = random.Random(7)
    rng.shuffle(others)
    n = len(others)
    runners = []
    for i, pid in enumerate(others):
        t0 = C0 + (C1 - C0) * (i / (n - 1)) ** 0.6      # the gaps shrink: one, then a stampede
        side = -1 if i % 2 == 0 else 1
        x0 = 540 + side * rng.uniform(30, 230)          # where they appear on the path
        runners.append({"t": round(t0, 3), "x": round(x0), "dx": round(side * rng.uniform(260, 520)),
                        "img": cut(os.path.join(cdir, pid + ".png"), 560),
                        "name": first(nm(pid)).upper()})
    arrivals = [r["t"] for r in runners]
    nword = str(n)
    when = datetime.date.fromisoformat(nxt).strftime("%a %-d %b").upper()
    hh, mm = map(int, S["time"].split(":"))
    clock = datetime.time(hh, mm).strftime("%-I:%M %p")
    esc = html.escape
    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    ch_img = [cut(os.path.join(cdir, p + ".png"), 760) for p in champs]
    ch_names = " & ".join(first(nm(p)).upper() for p in champs)

    # the standoff: everybody who charged, as a wall, back to front
    rows = [others[0:11], others[11:21], others[21:]]
    row_y, row_w = [640, 840, 1060], [250, 310, 380]
    wall = ""
    for r, ids in enumerate(rows):
        step = (W + row_w[r] * 0.35 - row_w[r]) / max(1, len(ids) - 1)
        for j, pid in enumerate(ids):
            img = next(x["img"] for x in runners if x is runners[others.index(pid)])
            wall += (f'<div class="lu" data-row="{r}" data-j="{j}" style="left:{-row_w[r] * 0.175 + j * step:.0f}px;'
                     f'top:{row_y[r]}px;width:{row_w[r]}px;height:{round(row_w[r] * 1.1)}px;z-index:{2 + r};'
                     f'background-image:url({img})"></div>')
    runs = "".join(f'<div class="run" id="r{i}" style="background-image:url({r["img"]})"></div>'
                   for i, r in enumerate(runners))
    plates = [("p0", "shot-4-lockers", "50% 45%", 0), ("p1", "shot-6-ask-alt", "50% 55%", 1),
              ("p2", "shot-6-ask-alt", "50% 55%", 2), ("p3", "shot-6-ask", "45% 50%", 3),
              ("p4", "shot-1-arrival", "60% 45%", 4)]
    stage = "".join(f'<div class="plate" id="{i}" data-scene="{s}" style="background-image:url('
                    f'{pic(os.path.join(mdir, f + ".jpg"))});background-position:{pos};transform-origin:{pos}"></div>'
                    for i, f, pos, s in plates)

    style = f"""
{bundle()}
:root{{--ink:#07040D;--sand:#F6EAD3;--peach:#FFB36B;--pink:#FF2D78;--gold:#FFC24A}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000;color:var(--sand);
  font-family:'Archivo',sans-serif;-webkit-font-smoothing:antialiased}}
#stage{{position:absolute;inset:0;overflow:hidden;z-index:0}}
.plate{{position:absolute;inset:0;background-size:cover;opacity:0}}
#scrim{{position:absolute;inset:0;z-index:1;pointer-events:none;
  background:linear-gradient(180deg,rgba(7,4,13,.66) 0,rgba(7,4,13,.2) 22%,rgba(7,4,13,.1) 45%,
  rgba(7,4,13,.35) 66%,rgba(7,4,13,.9) 90%,rgba(7,4,13,.96) 100%)}}
#red{{position:absolute;inset:0;z-index:1;pointer-events:none;opacity:0;
  background:radial-gradient(120% 80% at 50% 50%,rgba(255,45,120,0) 40%,rgba(255,45,120,.45) 100%)}}
.bar{{position:absolute;left:0;right:0;height:64px;background:#000;z-index:8}}
#bt{{top:0}} #bb{{bottom:0}}
#grain{{position:absolute;inset:-40px;z-index:7;opacity:.10;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px;z-index:20}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:.92;color:var(--sand);
  text-shadow:0 2px 0 rgba(7,4,13,.4),0 0 44px rgba(7,4,13,.75)}}
.h em{{font-style:normal;color:var(--pink)}}
.fitspan{{display:inline-block;white-space:nowrap}}
.kick{{font-size:28px;color:var(--peach);text-shadow:0 1px 4px rgba(7,4,13,.95)}}
.logo{{display:block;margin:0 auto;height:auto}}
.pill{{display:inline-flex;align-items:center;padding:14px 30px;border-radius:999px;background:var(--pink);
  color:var(--ink);font-family:'JetBrains Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.14em;text-transform:uppercase}}
.pill.gold{{background:var(--gold)}}
.co{{position:absolute;background-repeat:no-repeat;background-size:100% auto;background-position:center top}}
.run{{position:absolute;left:0;top:0;width:560px;height:616px;background-repeat:no-repeat;background-size:100% auto;
  opacity:0;transform-origin:50% 0;filter:drop-shadow(0 12px 24px rgba(0,0,0,.6))}}
.lu{{position:absolute;background-repeat:no-repeat;background-size:100% auto;background-position:center top;
  filter:drop-shadow(0 10px 20px rgba(7,4,13,.6))}}
#c1,#c2{{top:640px;width:760px;height:1300px;filter:drop-shadow(0 0 30px rgba(255,194,74,.6))}}
#c1{{left:-40px}} #c2{{left:360px;top:680px}}
#s1k{{top:210px}} #s1b{{top:270px;font-size:150px}}
#s1t{{top:1600px}}
#s2a{{top:780px;font-size:120px}} #s2b{{top:910px;font-size:170px}}
#s3k{{top:200px}} #s3n{{top:240px;font-size:200px}}
#s3t{{top:1600px}}
#s4b{{top:230px;font-size:150px}} #s4c{{top:380px;font-size:150px}}
#s4fade{{position:absolute;left:0;right:0;bottom:0;height:520px;z-index:10;
  background:linear-gradient(180deg,rgba(7,4,13,0),rgba(7,4,13,.95))}}
#s4d{{top:1560px;font-size:34px;color:var(--peach)}}
#s5logo{{top:210px}} #s5logo img{{width:560px}}
#s5k{{top:1040px}} #s5d{{top:1100px;font-size:150px}}
#s5c{{top:1260px;font-size:32px;color:var(--peach)}}
#s5p{{top:1360px}} #s5f{{top:1520px;font-size:32px;letter-spacing:.12em}}
"""
    body = f"""
<div id="stage">{stage}</div>
<div id="scrim"></div><div id="red"></div>
<div class="scene" id="sc1">
  <div class="blk c mono kick" id="s1k">{esc(pep['code'])} · {esc(pep['title'])}</div>
  <div class="blk c h" id="s1b"><span class="fitspan">THEY TOOK <em>IT.</em></span></div>
  <div class="co" id="c1" style="background-image:url({ch_img[0]})"></div>
  <div class="co" id="c2" style="background-image:url({ch_img[1]})"></div>
  <div class="blk c" id="s1t"><span class="pill gold">{esc(ch_names)} · THE SCORE</span></div>
</div>
<div class="scene" id="sc2">
  <div class="blk c h" id="s2a"><span class="fitspan">NOW EVERYONE'S</span></div>
  <div class="blk c h" id="s2b"><span class="fitspan"><em>COMING.</em></span></div>
</div>
<div class="scene" id="sc3">
  {runs}
  <div class="blk c mono kick" id="s3k">Challengers</div>
  <div class="blk c h" id="s3n" data-n="{n}">0</div>
  <div class="blk c" id="s3t"><span class="pill" id="s3tp">{esc(runners[0]['name'])}</span></div>
</div>
<div class="scene" id="sc4">
  {wall}
  <div id="s4fade"></div>
  <div class="blk c h" id="s4b"><span class="fitspan">{nword} CHALLENGERS.</span></div>
  <div class="blk c h" id="s4c"><span class="fitspan"><em>ONE SCORE.</em></span></div>
  <div class="blk c mono" id="s4d">{esc(ep['code'])} · {esc(ep['title'])}</div>
</div>
<div class="scene" id="sc5">
  <div class="blk" id="s5logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c mono kick" id="s5k">{esc(ep['code'])} · {esc(ep['title'])}</div>
  <div class="blk c h" id="s5d"><span class="fitspan">{when}</span></div>
  <div class="blk c mono" id="s5c">{clock} · {esc(S['venue'])}</div>
  <div class="blk c" id="s5p"><span class="pill">Come take it</span></div>
  <div class="blk c mono" id="s5f">{esc(S['host'])}</div>
</div>
<div class="bar" id="bt"></div><div class="bar" id="bb"></div><div id="grain"></div>
"""
    js = """
<script>
const DUR=%(dur)s, SCENES=%(scenes)s, RUN=%(runs)s, LIFE=%(life)s, STOP=%(stop)s;
window.__dur=DUR; window.__scenes=SCENES;
const E=id=>document.getElementById(id);
const clamp=(x,a,b)=>x<a?a:x>b?b:x;
const ease=u=>1-Math.pow(1-clamp(u,0,1),3);
const TRACK=0.06;
function enter(el,u,rise,track){const e=ease(u);el.style.opacity=clamp(u*1.6,0,1).toFixed(3);
  el.style.transform='translateY('+((1-e)*(rise===undefined?30:rise)).toFixed(2)+'px)';
  if(track)for(const s of el.querySelectorAll('.fitspan'))s.style.letterSpacing=((1-e)*TRACK).toFixed(4)+'em';}
function fitAll(){const sc=[...document.querySelectorAll('.scene')];sc.forEach(el=>el.style.display='block');
  for(const s of document.querySelectorAll('.fitspan')){const box=s.closest('.blk'),room=box.clientWidth,tgt=s.parentElement;
    let px=parseFloat(getComputedStyle(tgt).fontSize);s.style.letterSpacing=TRACK+'em';
    while(s.getBoundingClientRect().width>room&&px>10){px-=2;tgt.style.fontSize=px+'px';}
    s.style.letterSpacing='';if(px<=10)throw new Error('fit floor '+box.id);}
  sc.forEach(el=>el.style.display='none');}
function sceneAt(t){let i=0;for(let k=0;k<SCENES.length;k++)if(t>=SCENES[k])i=k;return i;}
const plates=[...document.querySelectorAll('.plate')], lus=[...document.querySelectorAll('.lu')];
window.__seek=function(t){
  t=clamp(t,0,DUR);const i=sceneAt(t),t0=SCENES[i],t1=i+1<SCENES.length?SCENES[i+1]:DUR,S=t-t0;
  document.querySelectorAll('.scene').forEach((el,k)=>el.style.display=k===i?'block':'none');
  const dark=t>=STOP&&t<SCENES[4];
  plates.forEach(p=>{const on=+p.dataset.scene===i&&!dark;p.style.opacity=on?'1':'0';if(!on)return;
    const u=clamp((t-t0)/(t1-t0),0,1);p.style.transform='scale('+(1.04+0.06*u).toFixed(4)+')';});
  if(dark)document.querySelectorAll('.scene').forEach(el=>el.style.display='none');
  E('grain').style.transform='translate('+((t*137)%%40-20).toFixed(1)+'px,'+((t*91)%%40-20).toFixed(1)+'px)';
  E('red').style.opacity='0';
  if(i===0){enter(E('s1k'),(S-0.2)/0.5,14);enter(E('s1b'),(S-0.4)/0.6,30,true);
    E('c1').style.opacity=clamp((S-0.1)/0.6,0,1).toFixed(3);E('c2').style.opacity=clamp((S-0.3)/0.6,0,1).toFixed(3);
    E('c1').style.transform='translateX('+(-10*S).toFixed(1)+'px)';E('c2').style.transform='translateX('+(10*S).toFixed(1)+'px)';
    enter(E('s1t'),(S-1.0)/0.5,18);}
  else if(i===1){enter(E('s2a'),(S-0.05)/0.4,24,true);enter(E('s2b'),(S-0.4)/0.4,30,true);}
  else if(i===2){
    // each runner: appears small on the path, charges at the camera, passes it
    let last=-1,count=0;
    RUN.forEach((r,k)=>{const el=E('r'+k),u=(t-r.t)/LIFE;
      if(u<0||u>1){el.style.opacity='0';return;}
      count++;last=k;
      const g=Math.pow(u,2.2);                 // perspective: slow far away, fast up close
      const s=0.22+2.6*g, x=r.x+r.dx*g, y=880-120*g+380*g*g;
      el.style.opacity=(u<0.12?u/0.12:u>0.82?(1-u)/0.18:1).toFixed(3);
      el.style.zIndex=String(Math.round(10+u*10));
      el.style.transform='translate('+(x-280*s).toFixed(1)+'px,'+y.toFixed(1)+'px) scale('+s.toFixed(4)+')';});
    let arrived=0;for(const r of RUN)if(t>=r.t)arrived++;
    enter(E('s3k'),S/0.3,10);E('s3n').textContent=String(arrived);E('s3n').style.opacity=arrived?'1':'0';
    const cur=RUN[Math.max(0,arrived-1)];E('s3tp').textContent=cur.name;E('s3t').style.opacity=arrived?'1':'0';
    E('red').style.opacity=(0.7*clamp((t-SCENES[2])/(SCENES[3]-SCENES[2]),0,1)).toFixed(3);}
  else if(i===3){
    for(const el of lus){const r=+el.dataset.row,j=+el.dataset.j,u=(S-r*0.12-(j%%4)*0.03)/0.25;
      el.style.opacity=clamp(u*3,0,1).toFixed(3);el.style.transform='translateY('+((1-ease(u))*60).toFixed(1)+'px)';}
    enter(E('s4b'),(S-0.15)/0.4,24,true);enter(E('s4c'),(S-0.45)/0.4,24,true);enter(E('s4d'),(S-0.8)/0.4,14);}
  else{const lu=ease(S/1.0);E('s5logo').style.opacity=clamp(S/0.5,0,1).toFixed(3);
    E('s5logo').style.transform='scale('+(1.06-0.06*lu).toFixed(4)+')';
    enter(E('s5k'),(S-0.3)/0.5,14);enter(E('s5d'),(S-0.5)/0.6,30,true);enter(E('s5c'),(S-0.9)/0.5,14);
    enter(E('s5p'),(S-1.2)/0.5,18);enter(E('s5f'),(S-1.5)/0.5,14);}
};
document.querySelectorAll('.scene').forEach(el=>el.style.display='block');
Promise.all([...document.fonts].map(f=>f.load().catch(()=>0))).then(()=>document.fonts.ready).then(()=>{fitAll();window.__seek(0);window.__ready=true;});
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "life": LIFE, "stop": STOP,
       "runs": json.dumps([{k: v for k, v in r.items() if k != "img"} for r in runners])}
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — they're all coming</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "scenes": SCENES, "arrivals": arrivals, "stop": STOP,
               "wav": os.path.join(SP, "video", "heist-ep-charge.wav")}, open(CUTJ, "w"))
    print(f"built {OUT}  {len(page)/1024:.0f}KB · {n} challengers · {when}")


if __name__ == "__main__":
    main()
