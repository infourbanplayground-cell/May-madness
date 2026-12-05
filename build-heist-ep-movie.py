# -*- coding: utf-8 -*-
"""Muscat Heist — the MOVIE teaser for the next episode, 1080x1920, 15s.

The owner, 5 Dec 2026: "create scenes … story cards that I can generate
images and then we can make like 10-15 second movie style video to tease the
next one. Make it about the same mission, the crew." The storyboard and the
prompts are brand/heist/nights/ep02/STORYBOARD.md; the owner made the pictures
in ChatGPT and they live in brand/heist/nights/ep02/movie/.

   0.0  arrival     the club from above, a black SUV pulls in    MON 7 DEC
   2.0  the plan    the blueprint, balls as pieces; the phone    THE BRIEFING IS OVER.
   4.5  the call    Hassan on the phone; then the ROLL CALL —    NOW THEY NEED A CREW.
                    night-one players' cut-outs on the lockers, one a beat
   8.5  the walk    the crew walking out                          EP.02 · THE CREW
  12.0  the ask     the courts waiting, the logo, the date        (stop just before)

Pictures are background motion only (push-in, drift); a picture whose
subjects fill its width (the walk) is FITTED, with a blurred copy of itself
behind, because a 3:4 frame covered into 9:16 loses a third of its width.

  STATE=<state.json> CUTS=<dir of <id>.png> python3.13 build-heist-ep-movie.py
  CUT=$SP/heist-ep-movie.cut.json python3.13 build-heist-audio.py
  PAGE=heist-ep-movie.html NAME=heist-ep02-movie WAV=heist-ep-movie.wav node record-heist-video.mjs
"""
import base64
import datetime
import html
import io
import json
import os
import sys

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "heist-ep-movie.html")
CUTJ = os.path.join(SP, "heist-ep-movie.cut.json")
W, H = 1080, 1920
DUR = 18.0
# THE STORY (owner, 5 Dec: "story could be better"): a rivalry, not a recruiting
# drive. Night one's champions are the marks; everybody is coming for them.
# text scenes (for the recorder's checks): night one, the marks + the phone,
# the call + the challengers, the walk, the ask
SCENES = [0.0, 2.6, 6.6, 12.0, 15.15]
ROLL = [8.6, 9.2, 9.8, 10.4, 11.0]          # the challengers, one a beat at 100bpm
DROPS = [3.15, 3.65]                        # the champions' polaroids land on the plan
CUES = {"door": 2.25, "drops": DROPS, "buzz": [5.75, 6.25], "answer": 6.6, "roll": ROLL,
        "riser": 11.4, "drop": 12.0, "stop": 15.0, "hit": 15.15}
CAST = ["Zak S", "Eathar", "Faris Namaani", "Mohammed Siyabi", "Nawaf Wahaibi"]
TIER = {"final": "GETAWAY", "sf": "INSIDE MAN", "qf": "THE JOB"}
TINTS = ["#FF2D78", "#FF7A2F", "#FFC24A", "#8B5CF6", "#FF4F8B"]
# (file, in, out, fade-in s, transform-origin, scale from, scale to, fit?)
# One steady camera move per picture, nothing on the beat. Dissolves where the
# story flows (arrival -> plan, phone -> call); hard cuts where it jolts (the
# buzz, the beat kicking in, the drop); black before the ask.
SHOTS = [("shot-1-arrival", 0.0, 2.9, 0.0, "78% 70%", 1.08, 1.24, False),
         ("shot-2-plan", 2.6, 5.6, 0.30, "72% 42%", 1.06, 1.16, False),
         ("shot-3a-phone", 5.6, 6.85, 0.0, "50% 72%", 1.04, 1.12, False),
         ("shot-3b-call", 6.6, 8.6, 0.25, "50% 25%", 1.04, 1.11, False),
         ("shot-4-lockers", 8.6, 12.0, 0.0, "50% 45%", 1.03, 1.09, False),
         ("shot-5-walk", 12.0, 15.0, 0.0, "50% 40%", 1.00, 1.07, True),
         ("shot-6-ask", 15.15, 18.0, 0.12, "45% 55%", 1.05, 1.13, False)]
LINES = [  # subtitles: (block id, text, from, to)
    ("sub1", "Night one, they cracked it.", 2.95, 4.2),
    ("sub2", "{champs}. Six\u2013three.", 4.3, 5.5),
    ("sub3", "\u2014 They're coming for the score Monday.", 6.9, 7.9),
    ("sub4", "\u2014 Then we need a crew.", 8.0, 8.55)]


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
    fade = fade.point(lambda v: 255 if v < 255 * 0.78 else int(255 * (1 - (v / 255 - 0.78) / 0.22)))
    im.putalpha(ImageChops.multiply(a, fade))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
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
    mdir = os.path.join(HERE, "brand", "heist", "nights", f"ep{k + 1:02d}", "movie")
    sess = next(s for s in st["sessions"] if s["date"] == prev)
    br = sess.get("bracket") or {}
    if not (br.get("final") or {}).get("winner"):
        raise SystemExit(f"{prev}'s final has no winner yet")
    by = {p["id"]: p for p in st["players"]}
    nm = lambda pid: (by.get(pid) or {}).get("name", "?")
    tier = {}
    for rnd in ("qf", "sf"):
        for m in br.get(rnd) or []:
            if m.get("winner"):
                tier[m["team2Id"] if m["winner"] == "team1" else m["team1Id"]] = TIER[rnd]
    f = br["final"]
    tier[f["team2Id"] if f["winner"] == "team1" else f["team1Id"]] = TIER["final"]
    tier[f["team1Id"] if f["winner"] == "team1" else f["team2Id"]] = "THE SCORE"
    of = {pid: t for t in sess["teams"] for pid in (t["p1Id"], t["p2Id"])}
    byname = {nm(p).lower(): p for p in of}
    crew = []
    for i, n in enumerate(os.environ.get("CAST", "|".join(CAST)).split("|")):
        pid = byname.get(n.lower())
        if not pid:
            raise SystemExit(f"{n} did not play {prev}")
        t = of[pid]
        crew.append({"img": cut(os.path.join(cdir, pid + ".png"), 1080), "name": first(nm(pid)).upper(),
                     "tag": f"{pep['code']} · " + (tier.get(t["id"]) or f"GROUP {t.get('group')}"),
                     "tint": TINTS[i % len(TINTS)]})
    if len(crew) != len(ROLL):
        raise SystemExit(f"the roll call needs {len(ROLL)} players")
    # the marks: last night's champions, as polaroids dropped on the plan
    ct = next(t for t in sess["teams"] if t["id"] == (f["team1Id"] if f["winner"] == "team1" else f["team2Id"]))
    pdir = os.environ.get("PORTRAITS") or os.path.join(SP, "portraits2")
    champs = [(first(nm(pid)), pic(os.path.join(pdir, pid + ".jpg"), 420)) for pid in (ct["p1Id"], ct["p2Id"])]
    champ_line = " and ".join(n.title() if n.islower() else n for n, _ in champs)
    sc = f.get("score") or {}
    words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    score_words = (f"{words[max(sc['t1'], sc['t2'])].capitalize()}\u2013{words[min(sc['t1'], sc['t2'])]}"
                   if sc else "")
    lines = [(b, t.replace("{champs}", champ_line).replace("Six\u2013three", score_words or "Clean"), a, z)
             for b, t, a, z in LINES]
    pwhen = datetime.date.fromisoformat(prev).strftime("%a %-d %b").upper()
    kau = durl(os.path.join(HERE, "brand", "heist", "fonts", "KaushanScript-normal-400-latin.woff2"), "font/woff2")

    when = datetime.date.fromisoformat(nxt).strftime("%a %-d %b").upper()
    hh, mm = map(int, S["time"].split(":"))
    clock = datetime.time(hh, mm).strftime("%-I:%M %p")
    esc = html.escape
    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    shots = []
    stage = ""
    for i, (name, a, b, fi, org, z0, z1, fit) in enumerate(SHOTS):
        u = pic(os.path.join(mdir, name + ".jpg"))
        if fit:
            stage += (f'<div class="under" id="u{i}" style="background-image:url({u})"></div>')
        inner = ""
        if name == "shot-2-plan":   # the polaroids ride the plate's own camera move
            for j, (cn, cu) in enumerate(champs):
                inner += (f'<div class="pola" id="pola{j}" style="left:{70 + 320 * j}px;top:{880 + 60 * j}px;'
                          f'--r:{-9 + 15 * j}deg"><div class="pp" style="background-image:url({cu})"></div>'
                          f'<div class="pn">{esc(cn.title() if cn.islower() else cn)}</div></div>')
        stage += (f'<div class="plate{" fit" if fit else ""}" id="p{i}" style="background-image:url({u});'
                  f'background-position:{org};transform-origin:{org}">{inner}</div>')
        shots.append({"a": a, "b": b, "fi": fi, "z0": z0, "z1": z1})

    style = f"""
{bundle()}
:root{{--navy:#0F1B2B;--ink:#07040D;--sand:#F6EAD3;--peach:#FFB36B;--pink:#FF2D78;--gold:#FFC24A}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000;color:var(--sand);
  font-family:'Archivo',sans-serif;-webkit-font-smoothing:antialiased}}
#stage{{position:absolute;inset:0;overflow:hidden;z-index:0}}
.plate{{position:absolute;inset:0;background-size:cover;opacity:0;will-change:transform,opacity}}
.plate.fit{{background-size:100% auto;background-repeat:no-repeat;background-position:50% 380px !important}}
.under{{position:absolute;inset:-60px;background-size:cover;background-position:center;filter:blur(38px) brightness(.55) saturate(1.2);opacity:0}}
#scrim{{position:absolute;inset:0;z-index:1;pointer-events:none;
  background:linear-gradient(180deg,rgba(7,4,13,.62) 0,rgba(7,4,13,.12) 20%,rgba(7,4,13,0) 45%,
  rgba(7,4,13,.28) 64%,rgba(7,4,13,.86) 88%,rgba(7,4,13,.94) 100%)}}
#tint{{position:absolute;inset:0;z-index:1;pointer-events:none;opacity:0;mix-blend-mode:color}}
/* the frame of a film: thin bars that stay put, never on the beat */
.bar{{position:absolute;left:0;right:0;height:64px;background:#000;z-index:8}}
#bt{{top:0}} #bb{{bottom:0}}
#grain{{position:absolute;inset:-40px;z-index:7;opacity:.10;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px;z-index:6}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:.92;color:var(--sand);
  text-shadow:0 2px 0 rgba(7,4,13,.4),0 0 44px rgba(7,4,13,.7)}}
.h em{{font-style:normal;color:var(--pink)}}
.fitspan{{display:inline-block;white-space:nowrap}}
.kick{{font-size:28px;color:var(--peach);text-shadow:0 1px 4px rgba(7,4,13,.95)}}
.hud{{font-family:'JetBrains Mono',monospace;font-size:26px;letter-spacing:.16em;color:var(--sand);
  text-transform:uppercase;text-shadow:0 1px 4px rgba(7,4,13,.95)}}
.sub{{top:1520px;font-size:46px;font-weight:600;font-stretch:100%;font-style:italic;color:#FFF6E6;
  text-shadow:0 2px 6px rgba(0,0,0,.95),0 0 30px rgba(0,0,0,.8);opacity:0}}
.logo{{display:block;margin:0 auto;height:auto}}
.pill{{display:inline-flex;align-items:center;padding:14px 30px;border-radius:999px;background:var(--pink);
  color:var(--ink);font-family:'JetBrains Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.14em;text-transform:uppercase}}
.co{{position:absolute;background-repeat:no-repeat;background-size:100% auto;background-position:center top}}
#s1a{{top:190px}} #s1b{{top:234px}}
@font-face{{font-family:'Kaushan Script';src:url({kau}) format('woff2')}}
.pola{{position:absolute;width:300px;padding:16px 16px 0;background:#F3EEE4;box-shadow:0 18px 40px rgba(0,0,0,.55);
  transform:rotate(var(--r));opacity:0}}
.pp{{width:268px;height:300px;background-size:cover;background-position:50% 12%;filter:saturate(.85) contrast(1.05)}}
.pn{{font-family:'Kaushan Script',cursive;font-size:40px;color:#B3123E;text-align:center;padding:6px 0 10px;line-height:1.1}}
#s2h{{top:190px}} #s2u{{top:234px;color:var(--pink)}}
#s3k{{top:200px}}
#s3big{{top:250px;font-size:250px;line-height:.86;z-index:2;color:transparent;
  -webkit-text-stroke:3px rgba(246,234,211,.9);text-shadow:none}}
#hero{{left:0;top:600px;width:1080px;height:1188px;z-index:3}}
#s3shard{{position:absolute;left:-200px;right:-200px;top:820px;height:420px;z-index:2;opacity:0;
  clip-path:polygon(0 30%,100% 0,100% 70%,0 100%)}}
#s3t{{top:1600px}}
#s4k{{top:200px}} #s4b{{top:250px;font-size:170px}}
#s5logo{{top:220px}} #s5logo img{{width:560px}}
#s5k{{top:1060px}} #s5d{{top:1120px;font-size:150px}}
#s5c{{top:1280px;font-size:32px;color:var(--peach)}}
#s5p{{top:1380px}} #s5f{{top:1540px;font-size:32px;letter-spacing:.12em}}
"""
    sub = lambda i: "".join(f'<div class="blk c sub" id="{b}">{esc(t)}</div>' for b, t, a, z in lines if b in i)
    body = f"""
<div id="stage">{stage}</div>
<div id="scrim"></div><div id="tint"></div>
<div class="scene" id="sc1">
  <div class="blk hud" id="s1a">{pwhen} · {esc(S['venue'])}</div>
  <div class="blk hud" id="s1b" style="color:var(--peach)">Night one</div>
</div>
<div class="scene" id="sc2">{sub(("sub1", "sub2"))}
  <div class="blk hud" id="s2h">Incoming call</div>
  <div class="blk hud" id="s2u">Unknown number</div>
</div>
<div class="scene" id="sc3">
  {sub(("sub3", "sub4"))}
  <div id="s3shard"></div>
  <div class="blk c mono kick" id="s3k">The challengers</div>
  <div class="blk c h" id="s3big"><span class="fitspan" id="s3bn">{esc(crew[0]['name'])}</span></div>
  <div class="co" id="hero"></div>
  <div class="blk c" id="s3t"><span class="pill" id="s3tp">{esc(crew[0]['tag'])}</span></div>
</div>
<div class="scene" id="sc4">
  <div class="blk c mono kick" id="s4k">{esc(ep['code'])} of {len(nights):02d}</div>
  <div class="blk c h" id="s4b"><span class="fitspan">{esc(ep['title'].upper())}</span></div>
</div>
<div class="scene" id="sc5">
  <div class="blk" id="s5logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c mono kick" id="s5k">{esc(ep['code'])} · {esc(ep['title'])}</div>
  <div class="blk c h" id="s5d"><span class="fitspan">{when}</span></div>
  <div class="blk c mono" id="s5c">{clock} · {esc(S['venue'])}</div>
  <div class="blk c" id="s5p"><span class="pill">Take the score</span></div>
  <div class="blk c mono" id="s5f">{esc(S['host'])}</div>
</div>
<div class="bar" id="bt"></div><div class="bar" id="bb"></div><div id="grain"></div>
"""
    js = """
<script>
const DROPS=%(drops)s, BUZZ=%(buzz)s; const DUR=%(dur)s, SCENES=%(scenes)s, ROLL=%(roll)s, SHOTS=%(shots)s, CREW=%(crew)s, LINES=%(lines)s;
window.__dur=DUR; window.__scenes=SCENES;
const E=id=>document.getElementById(id);
const clamp=(x,a,b)=>x<a?a:x>b?b:x;
const ease=u=>1-Math.pow(1-clamp(u,0,1),3);
const smooth=u=>{u=clamp(u,0,1);return u*u*(3-2*u);};
const TRACK=0.06;
function enter(el,u,rise,track){const e=ease(u);el.style.opacity=clamp(u*1.6,0,1).toFixed(3);
  el.style.transform='translateY('+((1-e)*(rise===undefined?30:rise)).toFixed(2)+'px)';
  if(track)for(const s of el.querySelectorAll('.fitspan'))s.style.letterSpacing=((1-e)*TRACK).toFixed(4)+'em';}
function hide(...ids){for(const i of ids)E(i).style.opacity='0';}
function typed(el,txt,u){el.textContent=txt.slice(0,Math.round(txt.length*clamp(u,0,1)));el.style.opacity=u>0?'1':'0';}
function fitAll(){const sc=[...document.querySelectorAll('.scene')];sc.forEach(el=>el.style.display='block');
  for(const s of document.querySelectorAll('.fitspan')){const box=s.closest('.blk'),room=box.clientWidth,tgt=s.parentElement;
    let px=parseFloat(getComputedStyle(tgt).fontSize);const keep=s.textContent;s.style.letterSpacing=TRACK+'em';
    if(s.id==='s3bn'){window.__crewPx=CREW.map(c=>{s.textContent=c.name;let p=250;tgt.style.fontSize=p+'px';
      while(s.getBoundingClientRect().width>room&&p>10){p-=2;tgt.style.fontSize=p+'px';}return p;});
      s.textContent=keep;px=window.__crewPx[0];tgt.style.fontSize=px+'px';}
    while(s.getBoundingClientRect().width>room&&px>10){px-=2;tgt.style.fontSize=px+'px';}
    s.textContent=keep;s.style.letterSpacing='';if(px<=10)throw new Error('fit floor '+box.id);}
  sc.forEach(el=>el.style.display='none');}
function sceneAt(t){let i=0;for(let k=0;k<SCENES.length;k++)if(t>=SCENES[k])i=k;return i;}
const HUD=[E('s1a').textContent,E('s1b').textContent,E('s2h').textContent,E('s2u').textContent];
window.__seek=function(t){
  t=clamp(t,0,DUR);const i=sceneAt(t),S=t-SCENES[i];
  document.querySelectorAll('.scene').forEach((el,k)=>el.style.display=k===i?'block':'none');
  // one steady camera move per picture; opacity is the only thing a cut or dissolve touches
  SHOTS.forEach((s,k)=>{const p=E('p'+k),un=E('u'+k);
    let o=0;if(t>=s.a&&t<=s.b){o=s.fi>0?smooth((t-s.a)/s.fi):1;}
    if(k===SHOTS.length-1&&t>=s.a)o=s.fi>0?smooth((t-s.a)/s.fi):1;
    // a dissolve: the outgoing shot stays under the incoming one until it is fully in
    const nx=SHOTS[k+1];if(nx&&nx.fi>0&&t>=nx.a&&t<=nx.a+nx.fi&&t<=s.b+nx.fi)o=1;
    p.style.opacity=o.toFixed(3);p.style.zIndex=String(k);if(un){un.style.opacity=o.toFixed(3);}
    const u=clamp((t-s.a)/(s.b-s.a),0,1);
    p.style.transform='scale('+(s.z0+(s.z1-s.z0)*u).toFixed(4)+')';});
  E('grain').style.transform='translate('+((t*137)%%40-20).toFixed(1)+'px,'+((t*91)%%40-20).toFixed(1)+'px)';
  E('tint').style.opacity='0';
  for(const [id,tx,a,z] of LINES){const el=E(id);if(!el)continue;
    el.style.opacity=(t<a||t>z)?'0':Math.min(clamp((t-a)/0.15,0,1),clamp((z-t)/0.12,0,1)).toFixed(3);}
  // the polaroids drop onto the plan, each landing on a knock in the score
  DROPS.forEach((d,j)=>{const el=E('pola'+j),u=(t-d)/0.28;el.style.opacity=clamp(u*3,0,1).toFixed(3);
    el.style.transform='rotate(var(--r)) translateY('+(-(1-ease(u))*60).toFixed(1)+'px) scale('+(1+0.25*(1-ease(u))).toFixed(4)+')';});
  if(i===0){typed(E('s1a'),HUD[0],(S-0.3)/0.8);typed(E('s1b'),HUD[1],(S-1.1)/0.5);}
  else if(i===1){const on=t>=SHOTS[2].a;
    if(on){typed(E('s2h'),HUD[2],(t-BUZZ[0]+0.1)/0.35);typed(E('s2u'),HUD[3],(t-BUZZ[0]-0.25)/0.35);}
    else hide('s2h','s2u');}
  else if(i===2){
    let m=-1;for(let k=0;k<ROLL.length;k++)if(t>=ROLL[k])m=k;
    if(m<0){hide('s3k','s3big','hero','s3t','s3shard');}
    else{const c=CREW[m],u=(t-ROLL[m])/0.30,dir=(m%%2)?1:-1,big=E('s3big'),age=t-ROLL[m];
      E('s3k').style.opacity='1';E('s3k').style.transform='none';
      E('s3bn').textContent=c.name;big.style.fontSize=window.__crewPx[m]+'px';
      big.style.opacity=clamp(u*2,0,1).toFixed(3);
      big.style.transform='translateX('+(dir*(50*(1-ease(u))-8*age)).toFixed(1)+'px)';
      const h=E('hero');h.style.backgroundImage='url('+c.img+')';h.style.opacity=clamp(u*3,0,1).toFixed(3);
      h.style.transform='translateX('+(-dir*(140*(1-ease(u))-12*age)).toFixed(1)+'px)';
      const sh=E('s3shard');sh.style.background=c.tint;sh.style.opacity=(0.8*clamp(u*2.5,0,1)).toFixed(3);
      sh.style.transform='translateX('+(dir*60*(1-ease(u))).toFixed(1)+'px) rotate('+(dir*-4)+'deg)';
      E('tint').style.background=c.tint;E('tint').style.opacity='0.28';
      E('s3tp').textContent=c.tag;E('s3t').style.opacity=clamp(u*2,0,1).toFixed(3);
      E('s3t').style.transform='translateY('+((1-ease(u))*18).toFixed(1)+'px)';}}
  else if(i===3){enter(E('s4k'),(S-0.6)/0.6,14);enter(E('s4b'),(S-0.9)/0.9,30,true);}
  else if(i===4){const lu=ease(S/1.0);E('s5logo').style.opacity=clamp(S/0.6,0,1).toFixed(3);
    E('s5logo').style.transform='scale('+(1.06-0.06*lu).toFixed(4)+')';
    enter(E('s5k'),(S-0.4)/0.5,14);enter(E('s5d'),(S-0.6)/0.6,30,true);enter(E('s5c'),(S-1.0)/0.5,14);
    enter(E('s5p'),(S-1.3)/0.5,18);enter(E('s5f'),(S-1.6)/0.5,14);}
};
document.querySelectorAll('.scene').forEach(el=>el.style.display='block');
Promise.all([...document.fonts].map(f=>f.load().catch(()=>0))).then(()=>document.fonts.ready).then(()=>{fitAll();window.__seek(0);window.__ready=true;});
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "roll": json.dumps(ROLL), "shots": json.dumps(shots),
       "crew": json.dumps(crew), "lines": json.dumps(lines), "drops": json.dumps(DROPS),
       "buzz": json.dumps(CUES["buzz"])}
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — the crew</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "scenes": SCENES, "cues": CUES,
               "wav": os.path.join(SP, "video", "heist-ep-movie.wav")}, open(CUTJ, "w"))
    print(f"built {OUT}  {len(page)/1024:.0f}KB · {ep['code']} {ep['title']} · {when}")


if __name__ == "__main__":
    main()
