# -*- coding: utf-8 -*-
"""Muscat Heist — the next-episode teaser cut from the owner's AI VIDEO clips
(owner, 5 Dec 2026: "enhance it the way you feel necessary"). The clips were
made in Sora / CapCut from the storyboard stills (STORYBOARD.md); this edits
them into the rivalry story and lays the titles over them.

Three layers, because the clips are real video now and the page renderer
seeks stills:
  1. BASE   ffmpeg: every clip trimmed, cropped to 9:16 (the landscape arrival
            around the car), joined with two dissolves and hard cuts; the
            champions' insert and the roll call stand on stills.
  2. TITLES a transparent page (HUD, subtitles, polaroids, the roll call's
            cut-outs, the end card) rendered frame by frame with
            omitBackground, then overlaid.
  3. SOUND  the clips' own ambience, placed with the picture, plus the story's
            effects (door, polaroid slaps, the buzz, a hit on every name, the
            last hit). NO MUSIC in the main export: the owner adds the track in
            CapCut. A second export carries a temp score.

  STATE=<state.json> CUTS=<cut-outs> CLIPS=<dir with c1..c6.mov> python3.13 build-heist-ep-final.py
"""
import base64
import datetime
import html
import io
import json
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
CLIPS = os.environ.get("CLIPS") or os.path.join(SP, "clips")
WORK = os.path.join(SP, "final")
OUTDIR = os.path.join(HERE, "brand", "heist", "nights", "ep02")
MDIR = os.path.join(OUTDIR, "movie")
W, H, FPS = 1080, 1920, 30
SR = 44100
CAST = ["Zak S", "Eathar", "Faris Namaani", "Mohammed Siyabi"]   # the featured four; the rest pile in after
TIER = {"final": "GETAWAY", "sf": "INSIDE MAN", "qf": "THE JOB"}
TINTS = ["#FF2D78", "#FF7A2F", "#FFC24A", "#8B5CF6", "#FF4F8B"]

# the cut: (name, source, source-in, duration, crop-x of a 9:16 window as a
# fraction of the slack, transition INTO the next ('d' dissolve / 'c' cut), speed)
SEGS = [("arrival", "c1", 0.6, 3.0, 0.42, "d", 1.0),
        ("plan", "c2", 0.0, 2.9, 0.30, "c", 1.0),
        ("champs", "still:champ-pair", 0, 1.7, 0.5, "c", 1.0),
        ("marks", "still:shot-2-plan", 0, 1.5, 0.5, "c", 1.0),
        ("phone", "c3", 0.4, 1.5, 0.5, "d", 1.0),
        ("call", "c5", 4.4, 3.4, 0.5, "c", 1.0),
        ("roll", "still:shot-4-lockers", 0, 4.7, 0.5, "c", 1.0),
        ("walk", "c6", 1.2, 4.2, 0.5, "c", 1.0),
        ("black", "black", 0, 0.18, 0.5, "c", 1.0),
        ("ask", "c4", 0.2, 3.4, 0.45, "c", 0.8)]
XD, XC = 0.35, 0.04          # dissolve / cut overlap


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(" ".join(cmd[:6]) + " ...\n" + r.stderr[-1500:])
    return r.stdout


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def pic(path, w=420):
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
    fade = fade.point(lambda v: 255 if v < 255 * 0.78 else int(255 * (1 - (v / 255 - 0.78) / 0.22)))
    im.putalpha(ImageChops.multiply(a, fade))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def first(name):
    w = (name or "?").split()
    return w[0] if len(w) == 1 or len(w[0]) > 3 else " ".join(w[:2])


def timeline():
    t, out = 0.0, []
    for i, (name, src, a, d, cx, tr, sp) in enumerate(SEGS):
        out.append({"name": name, "start": round(t, 3), "dur": d})
        ov = (XD if tr == "d" else XC) if i + 1 < len(SEGS) else 0
        t += d - ov
    return out, round(t + XC, 3)


# ── 1 · BASE ────────────────────────────────────────────────────────────────
def base(tl, dur):
    os.makedirs(WORK, exist_ok=True)
    parts = []
    for i, (name, src, a, d, cx, tr, sp) in enumerate(SEGS):
        out = os.path.join(WORK, f"seg{i}.mp4")
        vf_end = f"fps={FPS},format=yuv420p,setsar=1"
        if src == "black":
            run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={d}",
                 "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out])
        elif src.startswith("still:"):
            img = os.path.join(MDIR, src[6:] + ".jpg")
            n = int(d * FPS) + 2
            blur = ",boxblur=18:2,eq=brightness=-0.10" if name == "marks" else ""
            # a slow, steady push: zoompan on a 4x upscale so it does not step
            run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img, "-t", str(d), "-vf",
                 f"scale=-1:{H * 4}:flags=lanczos,crop={W * 4}:{H * 4},"
                 f"zoompan=z='1.03+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
                 f"{blur},{vf_end}", "-c:v", "libx264", "-crf", "14", out])
        else:
            p = os.path.join(CLIPS, src + ".mov")
            # a 9:16 window: full height, width h*9/16, placed at cx across the slack
            crop = f"crop='ih*9/16':ih:'(iw-ih*9/16)*{cx}':0"
            run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-i", p, "-t", str(d / sp * 1.0 + 0.05), "-an", "-vf",
                 f"setpts={1 / sp}*PTS,{crop},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,"
                 f"eq=saturation=1.06:contrast=1.03,trim=0:{d},setpts=PTS-STARTPTS,{vf_end}",
                 "-c:v", "libx264", "-crf", "14", out])
        parts.append(out)
    # join: xfade chain
    inputs, fc, last = [], [], "[0:v]"
    for p in parts:
        inputs += ["-i", p]
    for i in range(1, len(parts)):
        tr = SEGS[i - 1][5]
        dd = XD if tr == "d" else XC
        off = tl[i]["start"]
        lab = f"[x{i}]"
        fc.append(f"{last}[{i}:v]xfade=transition=fade:duration={dd}:offset={off}{lab}")
        last = lab
    fc.append(f"{last}noise=alls=5:allf=t,format=yuv420p[v]")
    out = os.path.join(WORK, "base.mp4")
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]",
         "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out])
    return out


# ── 2 · TITLES ──────────────────────────────────────────────────────────────
def titles(tl, dur, S, ep, pep, prev, nights, nxt, crew, champs, lines, rest, crowd):
    when = datetime.date.fromisoformat(nxt).strftime("%a %-d %b").upper()
    pwhen = datetime.date.fromisoformat(prev).strftime("%a %-d %b").upper()
    hh, mm = map(int, S["time"].split(":"))
    clock = datetime.time(hh, mm).strftime("%-I:%M %p")
    esc = html.escape
    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    kau = durl(os.path.join(HERE, "brand", "heist", "fonts", "KaushanScript-normal-400-latin.woff2"), "font/woff2")
    seg = {s["name"]: s for s in tl}
    pol = "".join(f'<div class="pola" id="pola{j}" style="left:{110 + 330 * j}px;top:{560 + 90 * j}px;--r:{-8 + 15 * j}deg">'
                  f'<div class="pp" style="background-image:url({u})"></div><div class="pn">{esc(n)}</div></div>'
                  for j, (n, u) in enumerate(champs))
    # the wall the challengers pile into, back row first: three staggered rows
    def rows_html(ids_imgs, cls, tops, widths, counts):
        out, k = "", 0
        for r, (top, w, n) in enumerate(zip(tops, widths, counts)):
            step = (W + w * 0.35 - w) / max(1, n - 1)
            for j in range(n):
                if k >= len(ids_imgs):
                    break
                out += (f'<div class="{cls}" data-k="{k}" data-row="{r}" style="left:{-w * 0.175 + j * step:.0f}px;'
                        f'top:{top}px;width:{w}px;height:{round(w * 1.1)}px;z-index:{4 + r};'
                        f'background-image:url({ids_imgs[k]})"></div>')
                k += 1
        return out
    nr = len(rest)
    wall = rows_html([x["img"] for x in rest], "wl", [700, 900, 1120], [240, 300, 370],
                     [nr // 3 + (nr % 3 > 0), nr // 3 + (nr % 3 > 1), nr // 3])
    nc = len(crowd)
    crowdh = rows_html(crowd, "cr", [1000, 1170, 1370], [230, 290, 360],
                       [nc // 3 + (nc % 3 > 0), nc // 3 + (nc % 3 > 1), nc // 3])
    sub = lambda ids: "".join(f'<div class="blk c sub" id="{b}">{esc(t)}</div>' for b, t, a, z in lines if b in ids)
    style = f"""
{bundle()}
@font-face{{font-family:'Kaushan Script';src:url({kau}) format('woff2')}}
:root{{--ink:#07040D;--sand:#F6EAD3;--peach:#FFB36B;--pink:#FF2D78;--gold:#FFC24A}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:transparent;color:var(--sand);
  font-family:'Archivo',sans-serif;-webkit-font-smoothing:antialiased}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.shade{{position:absolute;left:0;right:0;pointer-events:none}}
.top{{top:0;height:520px;background:linear-gradient(180deg,rgba(7,4,13,.7),rgba(7,4,13,0))}}
.bot{{bottom:0;height:640px;background:linear-gradient(0deg,rgba(7,4,13,.85),rgba(7,4,13,0))}}
.bar{{position:absolute;left:0;right:0;height:64px;background:#000;z-index:30}}
#bt{{top:0}} #bb{{bottom:0}}
.blk{{position:absolute;left:72px;right:72px;z-index:20}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:.92;color:var(--sand);
  text-shadow:0 2px 0 rgba(7,4,13,.4),0 0 44px rgba(7,4,13,.75)}}
.h em{{font-style:normal;color:var(--pink)}}
.fitspan{{display:inline-block;white-space:nowrap}}
.kick{{font-size:28px;color:var(--peach);text-shadow:0 1px 4px rgba(7,4,13,.95)}}
.hud{{font-family:'JetBrains Mono',monospace;font-size:28px;letter-spacing:.16em;color:var(--sand);
  text-transform:uppercase;text-shadow:0 1px 5px rgba(7,4,13,1)}}
#hud1,#hud3{{top:196px}}
.sub{{top:1520px;font-size:48px;font-weight:600;font-stretch:100%;font-style:italic;color:#FFF6E6;
  text-shadow:0 2px 6px rgba(0,0,0,.95),0 0 30px rgba(0,0,0,.8);opacity:0}}
.logo{{display:block;margin:0 auto;height:auto}}
.pill.gold{{background:var(--gold)}}
.pill{{display:inline-flex;align-items:center;padding:14px 30px;border-radius:999px;background:var(--pink);
  color:var(--ink);font-family:'JetBrains Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.14em;text-transform:uppercase}}
.pola{{position:absolute;width:330px;padding:18px 18px 0;background:#F3EEE4;box-shadow:0 22px 50px rgba(0,0,0,.6);
  transform:rotate(var(--r));opacity:0;z-index:10}}
.pp{{width:294px;height:330px;background-size:cover;background-position:50% 12%}}
.pn{{font-family:'Kaushan Script',cursive;font-size:44px;color:#B3123E;text-align:center;padding:6px 0 12px;line-height:1.1}}
#wash{{position:absolute;inset:0;opacity:0;z-index:1}}
#s6k{{top:200px}}
#s6big{{top:250px;font-size:250px;line-height:.86;z-index:2;color:transparent;
  -webkit-text-stroke:3px rgba(246,234,211,.9);text-shadow:none}}
#hero{{position:absolute;left:0;top:600px;width:1080px;height:1188px;z-index:3;background-repeat:no-repeat;
  background-size:100% auto;background-position:center top}}
#shard{{position:absolute;left:-200px;right:-200px;top:820px;height:420px;z-index:2;opacity:0;
  clip-path:polygon(0 30%,100% 0,100% 70%,0 100%)}}
#s6t{{top:1600px}}
#s7k{{top:220px}} #s7b{{top:270px;font-size:190px}}
#s9logo{{top:170px}} #s9logo img{{width:480px}}
#s9k{{top:560px}} #s9d{{top:610px;font-size:150px}}
#s9c{{top:770px;font-size:32px;color:var(--peach)}}
#s9p{{top:850px}} #s9f{{top:1600px;font-size:32px;letter-spacing:.12em}}
.wl,.cr{{position:absolute;background-repeat:no-repeat;background-size:100% auto;background-position:center top;
  opacity:0;filter:drop-shadow(0 10px 18px rgba(0,0,0,.6))}}
#s6n{{top:250px;font-size:130px;opacity:0}}
"""
    body = f"""
<div class="scene" id="sc_arrival"><div class="shade top"></div>
  <div class="blk hud" id="hud1">{pwhen} · {esc(S['venue'])}</div>
  <div class="blk hud" id="hud2" style="top:244px;color:var(--peach)">Night one</div></div>
<div class="scene" id="sc_plan"><div class="shade bot"></div>{sub(("sub1",))}</div>
<div class="scene" id="sc_champs"><div class="shade top"></div><div class="shade bot"></div>
  <div class="blk c" id="s3p" style="top:200px"><span class="pill gold">{esc(pep['code'])} · The Score</span></div>{sub(("sub2",))}</div>
<div class="scene" id="sc_marks"><div class="shade bot"></div>{pol}</div>
<div class="scene" id="sc_phone"><div class="shade top"></div>
  <div class="blk hud" id="hud3">Incoming call</div>
  <div class="blk hud" id="hud4" style="top:244px;color:var(--pink)">Unknown number</div></div>
<div class="scene" id="sc_call"><div class="shade bot"></div>{sub(("sub3", "sub4"))}</div>
<div class="scene" id="sc_roll"><div id="wash"></div><div class="shade bot"></div><div id="shard"></div>
  <div class="blk c mono kick" id="s6k">The challengers</div>
  <div class="blk c h" id="s6big"><span class="fitspan" id="s6bn">{esc(crew[0]['name'])}</span></div>
  <div id="hero"></div>
  {wall}
  <div class="blk c h" id="s6n"><span class="fitspan" id="s6nn">0 CHALLENGERS</span></div>
  <div class="blk c" id="s6t"><span class="pill" id="s6tp">{esc(crew[0]['tag'])}</span></div></div>
<div class="scene" id="sc_walk"><div class="shade top"></div>
  <div class="blk c mono kick" id="s7k">{esc(ep['code'])} of {len(nights):02d}</div>
  <div class="blk c h" id="s7b"><span class="fitspan">{esc(ep['title'].upper())}</span></div></div>
<div class="scene" id="sc_black"></div>
<div class="scene" id="sc_ask"><div class="shade top" style="height:1100px;background:linear-gradient(180deg,rgba(7,4,13,.8),rgba(7,4,13,.35) 70%,rgba(7,4,13,0))"></div>
  {crowdh}<div class="shade bot" style="height:420px;z-index:6"></div>
  <div class="blk" id="s9logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c mono kick" id="s9k">{esc(ep['code'])} · {esc(ep['title'])}</div>
  <div class="blk c h" id="s9d"><span class="fitspan">{when}</span></div>
  <div class="blk c mono" id="s9c">{clock} · {esc(S['venue'])}</div>
  <div class="blk c" id="s9p"><span class="pill">Take the score</span></div>
  <div class="blk c mono" id="s9f">{esc(S['host'])}</div></div>
<div class="bar" id="bt"></div><div class="bar" id="bb"></div>
"""
    roll0 = seg["roll"]["start"] + 0.15
    ROLL = [round(roll0 + 0.55 * k, 3) for k in range(len(crew))]
    # then the rest pile in, faster and faster
    p0, p1 = ROLL[-1] + 0.55, seg["roll"]["start"] + seg["roll"]["dur"] - 0.75
    PILE = [round(p0 + (p1 - p0) * (i / max(1, len(rest) - 1)) ** 0.62, 3) for i in range(len(rest))]
    marks0 = seg["marks"]["start"]
    DROPS = [round(marks0 + 0.1, 3), round(marks0 + 0.5, 3)]
    js = """
<script>
const PILE=%(pile)s, RESTN=%(restn)s, NTOT=%(ntot)s; const TL=%(tl)s, DUR=%(dur)s, CREW=%(crew)s, ROLL=%(roll)s, DROPS=%(drops)s, LINES=%(lines)s;
window.__dur=DUR; window.__scenes=TL.map(s=>s.start);
const E=id=>document.getElementById(id);
const clamp=(x,a,b)=>x<a?a:x>b?b:x;
const ease=u=>1-Math.pow(1-clamp(u,0,1),3);
const TRACK=0.06;
function enter(el,u,rise,track){const e=ease(u);el.style.opacity=clamp(u*1.6,0,1).toFixed(3);
  el.style.transform='translateY('+((1-e)*(rise===undefined?30:rise)).toFixed(2)+'px)';
  if(track)for(const s of el.querySelectorAll('.fitspan'))s.style.letterSpacing=((1-e)*TRACK).toFixed(4)+'em';}
const TXT={};for(const id of ['hud1','hud2','hud3','hud4'])TXT[id]=E(id).textContent;
function typed(id,u){const el=E(id);el.textContent=TXT[id].slice(0,Math.round(TXT[id].length*clamp(u,0,1)));el.style.opacity=u>0?'1':'0';}
function fitAll(){const sc=[...document.querySelectorAll('.scene')];sc.forEach(el=>el.style.display='block');
  for(const s of document.querySelectorAll('.fitspan')){const box=s.closest('.blk'),room=box.clientWidth,tgt=s.parentElement;
    let px=parseFloat(getComputedStyle(tgt).fontSize);const keep=s.textContent;s.style.letterSpacing=TRACK+'em';
    if(s.id==='s6bn'){window.__crewPx=CREW.map(c=>{s.textContent=c.name;let p=250;tgt.style.fontSize=p+'px';
      while(s.getBoundingClientRect().width>room&&p>10){p-=2;tgt.style.fontSize=p+'px';}return p;});
      s.textContent=keep;px=window.__crewPx[0];tgt.style.fontSize=px+'px';}
    if(s.id==='s6nn')s.textContent=NTOT+' CHALLENGERS';
    while(s.getBoundingClientRect().width>room&&px>10){px-=2;tgt.style.fontSize=px+'px';}
    s.textContent=keep;s.style.letterSpacing='';if(px<=10)throw new Error('fit floor '+box.id);}
  sc.forEach(el=>el.style.display='none');}
window.__seek=function(t){
  t=clamp(t,0,DUR);let i=0;for(let k=0;k<TL.length;k++)if(t>=TL[k].start)i=k;
  const seg=TL[i],S=t-seg.start;
  document.querySelectorAll('.scene').forEach(el=>el.style.display=el.id==='sc_'+seg.name?'block':'none');
  for(const [id,tx,a,z] of LINES){const el=E(id);el.style.opacity=(t<a||t>z)?'0':Math.min(clamp((t-a)/0.15,0,1),clamp((z-t)/0.12,0,1)).toFixed(3);}
  DROPS.forEach((d,j)=>{const el=E('pola'+j),u=(t-d)/0.28;el.style.opacity=clamp(u*3,0,1).toFixed(3);
    el.style.transform='rotate(var(--r)) translateY('+(-(1-ease(u))*80).toFixed(1)+'px) scale('+(1+0.3*(1-ease(u))).toFixed(4)+')';});
  if(seg.name==='arrival'){typed('hud1',(S-0.3)/0.8);typed('hud2',(S-1.2)/0.4);}
  if(seg.name==='champs'){enter(E('s3p'),(S-0.1)/0.4,16);}
  if(seg.name==='phone'){typed('hud3',(S-0.1)/0.35);typed('hud4',(S-0.45)/0.4);}
  if(seg.name==='roll'){let m=-1;for(let k=0;k<ROLL.length;k++)if(t>=ROLL[k])m=k;
    const els=['s6k','s6big','hero','s6t','shard'];
    if(m<0){els.forEach(x=>E(x).style.opacity='0');E('wash').style.opacity='0';}
    else{const c=CREW[m],u=(t-ROLL[m])/0.30,dir=(m%%2)?1:-1,age=t-ROLL[m],big=E('s6big');
      E('s6k').style.opacity='1';E('s6bn').textContent=c.name;big.style.fontSize=window.__crewPx[m]+'px';
      big.style.opacity=clamp(u*2,0,1).toFixed(3);
      big.style.transform='translateX('+(dir*(50*(1-ease(u))-8*age)).toFixed(1)+'px)';
      const h=E('hero');h.style.backgroundImage='url('+c.img+')';h.style.opacity=clamp(u*3,0,1).toFixed(3);
      h.style.transform='translateX('+(-dir*(140*(1-ease(u))-12*age)).toFixed(1)+'px)';
      const sh=E('shard');sh.style.background=c.tint;sh.style.opacity=(0.8*clamp(u*2.5,0,1)).toFixed(3);
      sh.style.transform='translateX('+(dir*60*(1-ease(u))).toFixed(1)+'px) rotate('+(dir*-4)+'deg)';
      const w=E('wash');w.style.background=c.tint;w.style.opacity='0.22';
      E('s6tp').textContent=c.tag;E('s6t').style.opacity=clamp(u*2,0,1).toFixed(3);}
    // the pile-in: the featured four give way to everybody else
    let q=0;for(const p of PILE)if(t>=p)q++;
    const piling=t>=PILE[0]-0.05;
    for(const el of document.querySelectorAll('.wl')){const k=+el.dataset.k,u=(t-PILE[k])/0.18;
      el.style.opacity=clamp(u*3,0,1).toFixed(3);el.style.transform='translateY('+((1-ease(u))*-70).toFixed(1)+'px) scale('+(1+0.35*(1-ease(u))).toFixed(4)+')';}
    if(piling){const fade=clamp((t-PILE[0]+0.05)/0.2,0,1);
      ['s6big','hero','shard'].forEach(x=>E(x).style.opacity=(1-fade).toFixed(3));
      E('s6n').style.opacity=fade.toFixed(3);E('s6nn').textContent=(CREW.length+q)+' CHALLENGERS';
      if(q>0){E('s6tp').textContent=q>=RESTN.length?'ALL COMING FOR THE SCORE':RESTN[q-1];}}
    else{E('s6n').style.opacity='0';}}
  if(seg.name==='walk'){enter(E('s7k'),(S-1.4)/0.6,14);enter(E('s7b'),(S-1.7)/0.9,30,true);}
  if(seg.name==='ask'){const lu=ease(S/1.0);E('s9logo').style.opacity=clamp(S/0.5,0,1).toFixed(3);
    E('s9logo').style.transform='scale('+(1.06-0.06*lu).toFixed(4)+')';
    enter(E('s9k'),(S-0.3)/0.5,14);enter(E('s9d'),(S-0.5)/0.6,30,true);enter(E('s9c'),(S-0.9)/0.5,14);
    enter(E('s9p'),(S-1.2)/0.5,18);enter(E('s9f'),(S-1.5)/0.5,14);
    for(const el of document.querySelectorAll('.cr')){const r=+el.dataset.row,k=+el.dataset.k,u=(S-0.2-r*0.15-(k%%5)*0.04)/0.35;
      el.style.opacity=clamp(u*2.5,0,1).toFixed(3);el.style.transform='translateY('+((1-ease(u))*80).toFixed(1)+'px)';}}
};
document.querySelectorAll('.scene').forEach(el=>el.style.display='block');
Promise.all([...document.fonts].map(f=>f.load().catch(()=>0))).then(()=>document.fonts.ready).then(()=>{fitAll();window.__seek(0);window.__ready=true;});
window.__seek(0);
</script>
""" % {"tl": json.dumps(tl), "dur": dur, "crew": json.dumps(crew), "roll": json.dumps(ROLL),
       "drops": json.dumps(DROPS), "lines": json.dumps(lines), "pile": json.dumps(PILE),
       "restn": json.dumps([x["name"] for x in rest]), "ntot": len(rest) + len(crew)}
    page = os.path.join(SP, "heist-ep-final.html")
    open(page, "w", encoding="utf-8").write(
        "<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — EP.02</title><style>"
        + style + "</style></head><body>" + body + js + "</body></html>")
    return page, ROLL, DROPS, PILE


# ── 3 · SOUND ───────────────────────────────────────────────────────────────
def sound(tl, dur, roll, drops, score, pile=()):
    N = int(SR * dur)
    T = np.arange(N) / SR
    rng = np.random.default_rng(10)
    amb, fx = np.zeros(N), np.zeros(N)

    def at(t):
        return int(round(t * SR))

    def add(buf, sig, t, g=1.0):
        i = at(t)
        if i >= N or i < 0:
            return
        j = min(N, i + len(sig))
        buf[i:j] += g * sig[: j - i]

    def env(n, a=0.002, d=0.3):
        t = np.arange(n) / SR
        return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

    def smooth(x, fc):
        n = max(3, int(SR / fc / 2))
        k = np.hanning(n * 2 + 1)
        return np.convolve(x, k / k.sum(), mode="same")

    def boom(f0, f1, dur_, d):
        n = int(dur_ * SR)
        t = np.arange(n) / SR
        f = f1 + (f0 - f1) * np.exp(-t / 0.05)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, d)

    def noise(dur_, fc, a, d):
        n = int(dur_ * SR)
        return smooth(rng.standard_normal(n), fc) * env(n, a, d)

    def saw(f, n):
        t = np.arange(n) / SR
        s = np.zeros(n)
        for dd in (-0.006, 0, 0.006):
            ph = f * (1 + dd) * t
            s += 2 * (ph - np.floor(ph + 0.5))
        return s / 3

    def chord(fs, dur_, fc, d):
        n = int(dur_ * SR)
        return smooth(sum(saw(f, n) for f in fs) / len(fs), fc) * env(n, 0.006, d)

    # The clips' own audio is NOT used: the generators put garbled AI "speech" in
    # it (owner, 5 Dec). The ambience is built here instead: night air under
    # everything, an engine for the arrival, a room tone for the lockers.
    seg = {s["name"]: s for s in tl}
    air = smooth(rng.standard_normal(N), 260)
    amb += 0.35 * air / max(1e-9, np.max(np.abs(air)))
    eng = (np.sin(2 * np.pi * 42 * T) + 0.5 * np.sin(2 * np.pi * 84 * T)) * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * T))
    a0 = seg["arrival"]
    amb += 0.18 * eng * np.clip(T / 0.8, 0, 1) * np.clip((a0["start"] + 2.5 - T) / 0.3, 0, 1)
    for nm_ in ("phone", "call", "roll"):
        s_ = seg[nm_]
        hum = np.sin(2 * np.pi * 100 * T) * 0.5 + np.sin(2 * np.pi * 50 * T)
        win = np.clip((T - s_["start"]) / 0.1, 0, 1) * np.clip((s_["start"] + s_["dur"] - T) / 0.1, 0, 1)
        amb += 0.05 * hum * win
    for (name, src, a, d, cx, tr, sp), s in zip(SEGS, tl):
        if True:
            continue
        wav = os.path.join(WORK, f"a_{name}.wav")
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-i", os.path.join(CLIPS, src + ".mov"), "-t", str(d / sp),
             "-vn", "-ac", "1", "-ar", str(SR), "-af", f"atempo={sp}" if sp != 1 else "anull", wav])
        with wave.open(wav) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32768.0
        f = min(len(x) // 4, int(0.12 * SR))
        x = x.copy()
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
        add(amb, x, s["start"], 0.8)

    door = boom(90, 40, 0.5, 0.12) * 0.9 + noise(0.5, 900, 0.001, 0.05) * 0.5
    add(fx, door, seg["arrival"]["start"] + 2.5, 0.5)
    for d in drops:                         # the polaroids slap down
        add(fx, noise(0.15, 3000, 0.0003, 0.03), d + 0.2, 0.7)
        add(fx, boom(200, 90, 0.2, 0.04), d + 0.2, 0.4)
    ph = seg["phone"]["start"]
    for b in (ph + 0.1, ph + 0.75):        # the buzz
        n = int(0.34 * SR)
        t = np.arange(n) / SR
        bz = smooth(np.sign(np.sin(2 * np.pi * 165 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t)), 1400)
        add(fx, bz * np.minimum(1, t / 0.01) * np.minimum(1, (0.34 - t) / 0.02), b, 0.28)
    for p_ in pile:                        # every challenger piling in: a short thud, quickening
        add(fx, boom(170, 70, 0.25, 0.05), p_, 0.45)
    for k, r in enumerate(roll):           # a hit on every name
        add(fx, boom(150, 55, 0.6, 0.12), r, 0.8)
        add(fx, noise(0.2, 5000, 0.0005, 0.05), r, 0.25)
    wk = seg["walk"]["start"]
    add(fx, boom(110, 32, 2.0, 0.9), wk + 1.6, 0.9)          # THE CREW lands
    ask = seg["ask"]["start"]
    add(fx, boom(110, 32, 2.0, 1.1), ask, 1.0)              # the date
    if score:
        # a TEMP score only: a low pulse from the call, building to the walk, a chord on the date
        call = seg["call"]["start"]
        t = call
        while t < wk + 4.0:
            g = 0.25 + 0.5 * clamp_((t - call) / (wk - call))
            add(fx, boom(120, 46, 0.4, 0.13), t, g)
            t += 0.6 if t < wk else 0.3
        add(fx, chord([73.42, 146.83, 174.61, 220.0, 293.66], dur - ask, 2400, 1.5), ask, 0.5)
    blk = seg["black"]
    i0, i1 = at(blk["start"] + 0.02), at(ask["start"] if isinstance(ask, dict) else ask)
    mix = 0.9 * amb + fx
    mix[i0:i1] = 0
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    mix /= max(1e-9, np.max(np.abs(mix))) / 0.89
    tail = int(0.4 * SR)
    mix[-tail:] *= np.linspace(1, 0, tail)
    out = os.path.join(WORK, "score.wav" if score else "sfx.wav")
    with wave.open(out, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out


def clamp_(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def main():
    S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
    st = json.load(open(os.environ.get("STATE") or os.path.join(SP, "he-ep2.json")))
    st = st.get("state", st)
    cdir = os.environ.get("CUTS") or os.path.join(SP, "ep02", "cut")
    pdir = os.environ.get("PORTRAITS") or os.path.join(SP, "portraits2")
    nights = S["nights"]
    today = datetime.date.today().isoformat()
    k = nights.index(os.environ["NEXT"]) if os.environ.get("NEXT") else next(
        (i for i, d in enumerate(nights) if d > today), None)
    nxt, prev = nights[k], nights[k - 1]
    ep, pep = S["episodes"][k], S["episodes"][k - 1]
    sess = next(s for s in st["sessions"] if s["date"] == prev)
    br = sess.get("bracket") or {}
    f = br.get("final") or {}
    if not f.get("winner"):
        raise SystemExit(f"{prev}'s final has no winner yet")
    by = {p["id"]: p for p in st["players"]}
    nm = lambda pid: (by.get(pid) or {}).get("name", "?")
    tier = {}
    for rnd in ("qf", "sf"):
        for m in br.get(rnd) or []:
            if m.get("winner"):
                tier[m["team2Id"] if m["winner"] == "team1" else m["team1Id"]] = TIER[rnd]
    tier[f["team2Id"] if f["winner"] == "team1" else f["team1Id"]] = TIER["final"]
    of = {pid: t for t in sess["teams"] for pid in (t["p1Id"], t["p2Id"])}
    byname = {nm(p).lower(): p for p in of}
    crew = []
    for i, n in enumerate(CAST):
        pid = byname[n.lower()]
        t = of[pid]
        crew.append({"img": cut(os.path.join(cdir, pid + ".png"), 1080), "name": first(nm(pid)).upper(),
                     "tag": f"{pep['code']} · " + (tier.get(t["id"]) or f"GROUP {t.get('group')}"),
                     "tint": TINTS[i % len(TINTS)]})
    ct = next(t for t in sess["teams"] if t["id"] == (f["team1Id"] if f["winner"] == "team1" else f["team2Id"]))
    adir = os.environ.get("CHAMP_ART") or os.path.join(SP, "champart")
    art = lambda p: next((x for x in (os.path.join(adir, f"ep{k:02d}-{p}.jpg"), os.path.join(pdir, p + ".jpg"))
                          if os.path.exists(x)))
    champs = [(first(nm(p)), pic(art(p), 520)) for p in (ct["p1Id"], ct["p2Id"])]
    champ_line = " and ".join(n for n, _ in champs)
    sc = f.get("score") or {}
    words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    score_words = f"{words[max(sc['t1'], sc['t2'])].capitalize()}–{words[min(sc['t1'], sc['t2'])]}"

    tl, dur = timeline()
    seg = {s["name"]: s for s in tl}
    P, C = seg["plan"]["start"], seg["call"]["start"]
    lines = [("sub1", "Night one, they cracked it.", P + 0.5, P + 2.6),
             ("sub2", f"{champ_line}. {score_words}.", seg["champs"]["start"] + 0.3, seg["champs"]["start"] + 1.6),
             ("sub3", "— They're coming for the score Monday.", C + 0.15, C + 1.65),
             ("sub4", "— Then we need a crew.", C + 1.8, C + 3.3)]
    featured = {byname[n.lower()] for n in CAST}
    champ_ids = {ct["p1Id"], ct["p2Id"]}
    rest = [{"img": cut(os.path.join(cdir, pid + ".png"), 380), "name": first(nm(pid)).upper()}
            for t in sorted(sess["teams"], key=lambda t: t["id"]) for pid in (t["p1Id"], t["p2Id"])
            if pid not in featured and pid not in champ_ids]
    import random
    random.Random(7).shuffle(rest)
    crowd = [cut(os.path.join(cdir, pid + ".png"), 360) for t in sess["teams"] for pid in (t["p1Id"], t["p2Id"])]
    page, roll, drops, pile = titles(tl, dur, S, ep, pep, prev, nights, nxt, crew, champs, lines, rest, crowd)
    print(f"timeline {dur}s: " + ", ".join(f"{s['name']}@{s['start']}" for s in tl))
    if os.environ.get("PAGE_ONLY"):
        return
    b = base(tl, dur)
    frames = os.path.join(WORK, "frames")
    run(["node", os.path.join(HERE, "ops", "render-overlay-frames.mjs"), page, frames, str(FPS), str(dur)])
    sfx, score = sound(tl, dur, roll, drops, False, pile), sound(tl, dur, roll, drops, True, pile)
    for wav, name in ((sfx, "ep02-teaser-final-NO-MUSIC.mp4"), (score, "ep02-teaser-final-temp-score.mp4")):
        run(["ffmpeg", "-y", "-v", "error", "-i", b, "-framerate", str(FPS), "-i", os.path.join(frames, "f%05d.png"),
             "-i", wav, "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
             "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "18", "-preset", "slow",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", os.path.join(OUTDIR, name)])
        print("wrote", os.path.relpath(os.path.join(OUTDIR, name), HERE))


if __name__ == "__main__":
    main()
