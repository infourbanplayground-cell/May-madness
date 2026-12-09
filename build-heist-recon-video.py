# -*- coding: utf-8 -*-
"""Muscat Heist — THE RECON, a surveillance-cut hype story for a night in play.
1080x1920, 18s, 132 bpm.

The owner, 9 Dec 2026 ("video for today, excitement different, make it hype"),
with EP.03 under way. Deliberately NOT the LIVE NOW film again: that one is a
poster that moves; this is a feed being watched. REC, a running timecode,
scanlines, an RGB tear on every cut, and a reticle locking on to faces.

   0.0  incoming     ● REC · INCOMING FEED → EP.0N / <TITLE> slams in
   3.2  the hunted   every past champion playing tonight, locked on one a hit,
                     with the NEW partner they came back with
   7.6  live feed    a 2x2 CCTV wall of tonight's pairs, one camera cuts a beat
  11.8  the stakes   N CREWS. / N GROUPS. / ONE CROWN. then the take
  14.8  the ask      LIVE NOW · WHO TAKES IT? · the link

Every name is the live state's, every figure heist-season.json's; the pool is
DERIVED. Refuses unless the night is today, drawn and not completed.

  STATE=<state.json> PORTRAITS=<dir> python3 build-heist-recon-video.py
  CUT=$SP/heist-recon.cut.json python3.13 build-heist-audio.py
  PAGE=heist-recon.html NAME=heist-recon WAV=heist-recon.wav node record-heist-video.mjs
"""
import base64
import datetime
import html
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "heist-recon.html")
CUT = os.path.join(SP, "heist-recon.cut.json")
ART = os.path.join(HERE, "brand", "heist", "art")

W, H = 1080, 1920
DUR = 18.0
BPM = 132.0
SPB = 60.0 / BPM
SCENES = [0.0, 3.2, 7.6, 11.8, 14.8]
HERO = SCENES[:]
BEATS = [round(k * SPB, 3) for k in range(int(DUR / SPB) + 1) if k * SPB < DUR]
LOCKS = [3.2, 4.65, 6.1]                                 # one champion a lock
CAMS = [round(7.6 + (k + 1) * SPB, 3) for k in range(8)]  # a camera cuts each beat
SLAMS = [11.8, round(11.8 + 2 * SPB, 3), round(11.8 + 4 * SPB, 3)]
NUM = ["ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN",
       "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN", "SEVENTEEN",
       "EIGHTEEN", "NINETEEN", "TWENTY"]


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def art(name):
    p = os.path.join(ART, name[:-4] + "-1200.webp")
    return durl(p, "image/webp") if os.path.exists(p) else durl(os.path.join(ART, name), "image/jpeg")


def face(path, box=(620, 780)):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail(box)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=82)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def first(name):
    w = (name or "?").split()
    return w[0] if len(w) == 1 or len(w[0]) > 3 else " ".join(w[:2])


def main():
    S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
    st = json.load(open(os.environ.get("STATE") or os.path.join(SP, "he-now.json")))
    st = st.get("state", st)
    pdir = os.environ.get("PORTRAITS") or os.path.join(SP, "ep03p")
    today = datetime.date.today().isoformat()
    date = os.environ.get("NIGHT") or today
    if date not in S["nights"]:
        raise SystemExit(f"{date} is not a Heist night")
    k = S["nights"].index(date)
    sess = next((s for s in st["sessions"] if s["date"] == date), None)
    if not sess or not sess.get("teams"):
        raise SystemExit("tonight has no teams yet")
    if sess.get("completed") and not os.environ.get("ANYDAY"):
        raise SystemExit("tonight is completed — this film says LIVE NOW")
    if date != today and not os.environ.get("ANYDAY"):
        raise SystemExit(f"{date} is not today ({today})")

    ep = S["episodes"][k]
    pool = sum(S["seasonPrizes"]) + S["voucher"] * 2 * len(S["nights"])
    assert pool == 412, f"pool derived as {pool}; the posts assert 412"
    by = {p["id"]: p for p in st["players"]}
    nm = lambda pid: (by.get(pid) or {}).get("name", "?")
    have = lambda pid: os.path.exists(os.path.join(pdir, pid + ".jpg"))
    teams = sorted(sess["teams"], key=lambda t: (t.get("group") or "", t["id"]))
    team_of = {pid: t for t in teams for pid in (t["p1Id"], t["p2Id"])}
    ngroups = len({t.get("group") for t in teams})

    # THE HUNTED: every past night's champions who are playing tonight
    hunted = []
    for j, d in enumerate(S["nights"][:k]):
        ps = next((s for s in st["sessions"] if s["date"] == d), None)
        fin = ((ps or {}).get("bracket") or {}).get("final") or {}
        if not fin.get("winner"):
            continue
        wid = fin["team1Id"] if fin["winner"] == "team1" else fin["team2Id"]
        wt = next(t for t in ps["teams"] if t["id"] == wid)
        for pid in (wt["p1Id"], wt["p2Id"]):
            t = team_of.get(pid)
            if t and have(pid):
                mate = t["p2Id"] if t["p1Id"] == pid else t["p1Id"]
                was = wt["p2Id"] if wt["p1Id"] == pid else wt["p1Id"]
                hunted.append([face(os.path.join(pdir, pid + ".jpg")), nm(pid).upper(),
                               f"{S['episodes'][j]['code']} CHAMPION",
                               ("NEW PARTNER · " if mate != was else "SAME PARTNER · ")
                               + nm(mate).upper() + " · GROUP " + (t.get("group") or "?")])
    hunted = hunted[:len(LOCKS)]
    if len(hunted) < len(LOCKS):
        raise SystemExit(f"only {len(hunted)} past champions with portraits tonight; the cut needs {len(LOCKS)}")
    split = all(h[3].startswith("NEW") for h in hunted)

    # THE FEED: pairs with both portraits, walking the groups
    full = [t for t in teams if have(t["p1Id"]) and have(t["p2Id"])]
    gs = sorted({t.get("group") for t in full})
    pools = {g: [t for t in full if t.get("group") == g] for g in gs}
    feed, gi = [], 0
    while len(feed) < 4 + len(CAMS) and any(pools.values()):
        g = gs[gi % len(gs)]
        if pools[g]:
            feed.append(pools[g].pop(0))
        gi += 1
    if len(feed) < 4 + len(CAMS):
        raise SystemExit(f"only {len(feed)} pairs with two portraits; the feed needs {4 + len(CAMS)}")
    cams = [[face(os.path.join(pdir, t["p1Id"] + ".jpg"), (300, 380)),
             face(os.path.join(pdir, t["p2Id"] + ".jpg"), (300, 380)),
             f"{first(nm(t['p1Id']))} & {first(nm(t['p2Id']))}".upper(),
             "GROUP " + (t.get("group") or "?")] for t in feed]

    esc = html.escape
    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    eps = S["episodes"]
    plates = [("p0", art(ep["art"]), ep.get("artPos", "center"), 0),
              ("p1", art(eps[4]["art"]), eps[4].get("artPos", "center"), 1),
              ("p2", art(eps[1]["art"]), eps[1].get("artPos", "center"), 2),
              ("p3", art(eps[8]["art"]), eps[8].get("artPos", "center"), 3),
              ("p4", art(ep["art"]), ep.get("artPos", "center"), 4)]
    stage = "".join(
        f'<div class="plate" id="{i}" data-scene="{s}" style="background-image:url({u});'
        f'background-position:{pos}"></div>' for i, u, pos, s in plates)
    nteams = len(teams)
    slams = [f"{NUM[nteams] if nteams < len(NUM) else nteams} CREWS.",
             f"{NUM[ngroups]} GROUPS.", "ONE CROWN."]
    hh, mm = map(int, S["time"].split(":"))

    style = f"""
{bundle()}
:root{{--navy:#0F1B2B;--ink:#07040D;--sand:#F6EAD3;--peach:#FFB36B;--pink:#FF2D78;
  --cyan:#3FF2E0;--gold:#FFC24A;--mist:#D8DEE8;--line:rgba(246,234,211,.28)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--ink);color:var(--sand);
  font-family:'Archivo',sans-serif;-webkit-font-smoothing:antialiased}}
#stage{{position:absolute;inset:0;overflow:hidden;z-index:0}}
.plate{{position:absolute;inset:0;background-size:cover;opacity:0;will-change:transform,opacity}}
#scrim{{position:absolute;inset:0;z-index:1;pointer-events:none;
  background:linear-gradient(180deg,rgba(7,4,13,.86) 0,rgba(7,4,13,.58) 26%,rgba(7,4,13,.50) 50%,
  rgba(7,4,13,.88) 74%,rgba(7,4,13,.96) 100%)}}
#tint{{position:absolute;inset:0;z-index:1;pointer-events:none;mix-blend-mode:color;opacity:0;background:#0b6b66}}
#flash{{position:absolute;inset:0;z-index:2;background:#FFF6E6;opacity:0;pointer-events:none}}
#scan{{position:absolute;inset:0;z-index:5;pointer-events:none;opacity:.22;
  background:repeating-linear-gradient(180deg,rgba(0,0,0,.55) 0 2px,transparent 2px 5px)}}
#vig{{position:absolute;inset:0;z-index:5;pointer-events:none;
  background:radial-gradient(130% 90% at 50% 50%,transparent 55%,rgba(0,0,0,.7) 100%)}}
.tear{{position:absolute;left:0;right:0;z-index:4;pointer-events:none;opacity:0;mix-blend-mode:screen}}
#grain{{position:absolute;inset:-40px;z-index:5;opacity:.12;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
/* the HUD sits outside the scenes, inside the safe band */
.hud{{position:absolute;z-index:6;font-family:'JetBrains Mono',monospace;font-weight:500;font-size:26px;
  letter-spacing:.14em;color:var(--sand);text-shadow:0 1px 3px rgba(0,0,0,.9)}}
#hrec{{top:186px;left:72px;display:flex;align-items:center;gap:12px}}
#hrec i{{display:inline-block;width:20px;height:20px;border-radius:50%;background:#FF2D2D}}
#htc{{top:186px;right:72px}}
#hcam{{top:1676px;left:72px;color:var(--cyan)}}
#hloc{{top:1676px;right:72px;color:var(--mist)}}
.crn{{position:absolute;z-index:6;width:64px;height:64px;border:0 solid var(--sand);opacity:.8}}
#c1{{top:160px;left:36px;border-top-width:4px;border-left-width:4px}}
#c2{{top:160px;right:36px;border-top-width:4px;border-right-width:4px}}
#c3{{top:1696px;left:36px;border-bottom-width:4px;border-left-width:4px}}
#c4{{top:1696px;right:36px;border-bottom-width:4px;border-right-width:4px}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:.92;color:var(--sand)}}
.h em{{font-style:normal;color:var(--pink)}}
.fitspan,.fitsub{{display:inline-block;white-space:nowrap}}
.kick{{font-size:28px;color:var(--cyan)}}
.logo{{display:block;margin:0 auto;height:auto}}
.live{{display:inline-flex;align-items:center;gap:16px;padding:14px 30px;border-radius:999px;
  background:var(--pink);color:var(--ink);font-weight:800;font-stretch:112%;font-size:40px;letter-spacing:.06em}}
.dot{{width:22px;height:22px;border-radius:50%;background:var(--ink)}}
/* 1 · incoming */
#s1k{{top:520px;font-size:30px}}
#s1a{{top:600px;font-size:210px}}
#s1t{{top:830px;font-size:130px}}
#s1logo{{top:1080px}} #s1logo img{{width:560px}}
/* 2 · the hunted */
#s2k{{top:250px}}
#s2b{{top:300px;font-size:130px}}
#s2f{{top:480px;left:200px;right:200px;height:780px;border:4px solid var(--sand);
  background-size:cover;background-position:center 0%;box-shadow:0 30px 70px rgba(0,0,0,.6)}}
#s2f svg{{position:absolute;inset:0;width:100%;height:100%}}
#s2tag{{top:500px;left:220px;right:auto;padding:8px 16px;background:var(--pink);color:var(--ink);
  font-size:26px;font-weight:700}}
#s2n{{top:1300px;font-size:96px}}
#s2p{{top:1430px;font-size:30px;color:var(--peach)}}
#s2c{{top:1520px;font-size:26px;color:var(--mist)}}
/* 3 · live feed */
#s3k{{top:250px}}
#s3b{{top:300px;font-size:150px}}
#s3grid{{top:500px;display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.cam{{position:relative;height:560px;border:3px solid rgba(246,234,211,.7);overflow:hidden;background:#111}}
.cam .fa,.cam .fb{{position:absolute;top:0;bottom:90px;width:50%;background-size:cover;background-position:center 0%}}
.cam .fa{{left:0}} .cam .fb{{right:0}}
.cam .cl{{position:absolute;top:12px;left:12px;font-family:'JetBrains Mono',monospace;font-size:20px;
  letter-spacing:.12em;padding:4px 10px;background:rgba(7,4,13,.78);color:var(--cyan)}}
.cam .cn{{position:absolute;left:0;right:0;bottom:0;height:90px;display:flex;align-items:center;justify-content:center;
  padding:0 12px;background:var(--ink)}}
.cam .cn span{{font-weight:800;font-stretch:112%;text-transform:uppercase;white-space:nowrap;color:var(--sand)}}
.cam .cut{{position:absolute;inset:0;background:#fff;opacity:0}}
#s3c{{top:1660px;font-size:1px;opacity:0}}
/* 4 · the stakes */
#s4k{{top:420px}}
#s4w{{top:500px;font-size:200px}}
#s4n{{top:820px;font-size:300px;line-height:.86;letter-spacing:-.03em;color:var(--sand)}}
#s4u{{top:1110px;font-size:36px;color:var(--peach)}}
#s4r{{top:1260px;font-size:30px;color:var(--sand);line-height:1.8}}
#s4r b{{color:var(--gold);font-weight:700}}
/* 5 · the ask */
#s5live{{top:330px}}
#s5b{{top:470px;font-size:220px;line-height:1.06}}
#s5c{{top:930px;font-size:30px;color:var(--cyan)}}
#s5logo{{top:1030px}} #s5logo img{{width:520px}}
#s5f{{top:1500px;font-size:36px;color:var(--sand);letter-spacing:.12em}}
"""

    lock_svg = """<svg viewBox="0 0 100 100" preserveAspectRatio="none"><g id="ret" fill="none" stroke="#3FF2E0" stroke-width=".7">
<path d="M8 22V8h14M78 8h14v14M92 78v14H78M22 92H8V78"/><circle cx="50" cy="38" r="15"/>
<path d="M50 18v10M50 48v10M30 38h10M60 38h10"/></g></svg>"""

    body = f"""
<div id="stage">{stage}</div>
<div id="tint"></div><div id="scrim"></div><div id="flash"></div>
<div class="tear" id="t1"></div><div class="tear" id="t2"></div><div class="tear" id="t3"></div>

<div class="scene" id="sc1">
  <div class="blk c mono kick" id="s1k">Incoming feed · {esc(ep['code'])} of {len(S['nights']):02d}</div>
  <div class="blk c h" id="s1a"><span class="fitspan">{esc(ep['code'])}</span></div>
  <div class="blk c h" id="s1t"><span class="fitspan"><em>{esc(ep['title'].upper())}</em></span></div>
  <div class="blk" id="s1logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
</div>

<div class="scene" id="sc2">
  <div class="blk c mono kick" id="s2k">{'The champions are back' if not split else 'Last champions · split up'}</div>
  <div class="blk c h" id="s2b"><span class="fitspan">TARGETS <em>LOCKED</em></span></div>
  <div class="blk" id="s2f">{lock_svg}</div>
  <div class="blk mono" id="s2tag">{esc(hunted[0][2])}</div>
  <div class="blk c h" id="s2n"><span class="fitspan" id="s2nn" data-alts='{esc(json.dumps([h[1] for h in hunted]))}'>{esc(hunted[0][1])}</span></div>
  <div class="blk c mono" id="s2p"><span class="fitsub" id="s2pp" data-alts='{esc(json.dumps([h[3] for h in hunted]))}'>{esc(hunted[0][3])}</span></div>
  <div class="blk c mono" id="s2c">Everyone is coming for them</div>
</div>

<div class="scene" id="sc3">
  <div class="blk c mono kick" id="s3k">Live feed · {esc(S['venue'])}</div>
  <div class="blk c h" id="s3b"><span class="fitspan">{nteams} <em>CREWS</em></span></div>
  <div class="blk" id="s3grid">{''.join(f'<div class="cam" id="cam{i}"><div class="fa"></div><div class="fb"></div><div class="cl">CAM 0{i + 1}</div><div class="cn"><span></span></div><div class="cut"></div></div>' for i in range(4))}</div>
</div>

<div class="scene" id="sc4">
  <div class="blk c mono kick" id="s4k">The stakes</div>
  <div class="blk c h" id="s4w"><span class="fitspan" id="s4ww" data-alts='{esc(json.dumps(slams))}'>{esc(slams[0])}</span></div>
  <div class="blk c h" id="s4n" data-n="{pool}">{pool}</div>
  <div class="blk c mono" id="s4u">OMR on the table this season</div>
  <div class="blk c mono" id="s4r">Tonight's champions · <b>{S['voucher']} OMR each</b><br>Reach the knockout · <b>a card</b></div>
</div>

<div class="scene" id="sc5">
  <div class="blk c" id="s5live"><span class="live"><span class="dot"></span>LIVE NOW</span></div>
  <div class="blk c h" id="s5b"><span class="fitspan">WHO</span><br><span class="fitspan">TAKES <em>IT?</em></span></div>
  <div class="blk c mono" id="s5c">{esc(ep['code'])} · {esc(ep['title'])} · tonight</div>
  <div class="blk" id="s5logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c mono" id="s5f">{esc(S['host'])}</div>
</div>

<div class="hud" id="hrec"><i></i>REC</div><div class="hud" id="htc">17:30:00:00</div>
<div class="hud" id="hcam">CAM 01</div><div class="hud" id="hloc">{esc(ep['code'])} · MUSCAT</div>
<div class="crn" id="c1"></div><div class="crn" id="c2"></div><div class="crn" id="c3"></div><div class="crn" id="c4"></div>
<div id="scan"></div><div id="vig"></div><div id="grain"></div>
"""

    js = """
<script>
const DUR = %(dur)s, SCENES = %(scenes)s, BEATS = %(beats)s, HERO = %(hero)s,
      LOCKS = %(locks)s, CAMS = %(cams)s, SLAMS = %(slams)s, HUNT = %(hunt)s, FEED = %(feed)s,
      POOL = %(pool)s, H0 = %(h0)s;
window.__dur = DUR; window.__scenes = SCENES;
const E = id => document.getElementById(id);
const clamp = (x,a,b) => x < a ? a : x > b ? b : x;
const ease = u => 1 - Math.pow(1 - clamp(u,0,1), 3);
const inout = u => { u = clamp(u,0,1); return u < .5 ? 4*u*u*u : 1 - Math.pow(-2*u+2,3)/2; };
const hash = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const ALLCUTS = [...SCENES, ...LOCKS, ...CAMS, ...SLAMS];
function enter(el, u, rise) {
  const e = ease(u);
  el.style.opacity = clamp(u * 1.6, 0, 1).toFixed(3);
  el.style.transform = 'translateY(' + ((1 - e) * (rise === undefined ? 30 : rise)).toFixed(2) + 'px)';
}
// a SLAM lands from big to size; scale is on the block, and only before it settles
function slam(el, u) {
  const e = ease(u);
  el.style.opacity = clamp(u * 3, 0, 1).toFixed(3);
  el.style.transform = u < 1 ? 'scale(' + (1 + 0.35 * (1 - e)).toFixed(4) + ')' : 'none';
}
function energy(t) {
  let e = 0;
  for (const b of BEATS) {
    const u = (t - (b - 0.02)) / 0.24;
    if (u >= 0 && u <= 1) e = Math.max(e, Math.pow(1 - u, 3) * (HERO.includes(b) ? 1 : 0.45));
  }
  for (const b of ALLCUTS) { const u = (t - b) / 0.24; if (u >= 0 && u <= 1) e = Math.max(e, Math.pow(1 - u, 3)); }
  return clamp(e, 0, 1);
}
const camSize = {};
function fitAll() {
  const sc = [...document.querySelectorAll('.scene')];
  sc.forEach(el => el.style.display = 'block');
  for (const s of document.querySelectorAll('.fitspan, .fitsub')) {
    const box = s.closest('.blk'), room = box.clientWidth;
    if (room <= 0) throw new Error('fit: ' + box.id + ' has no width');
    const tgt = box;
    let px = parseFloat(getComputedStyle(tgt).fontSize);
    const keep = s.textContent;
    const texts = s.dataset.alts ? JSON.parse(s.dataset.alts) : [keep];
    for (const tx of texts) { s.textContent = tx;
      while (s.getBoundingClientRect().width > room && px > 10) { px -= 2; tgt.style.fontSize = px + 'px'; } }
    s.textContent = keep;
    if (px <= 10) throw new Error('fit: ' + box.id + ' hit the floor');
  }
  // every camera name gets its own size, worked out once against the real cell
  const cell = document.querySelector('.cam .cn'), sp = cell.firstChild;
  const room = cell.clientWidth - 24;
  for (const f of FEED) { let px = 42; sp.style.fontSize = px + 'px'; sp.textContent = f[2];
    while (sp.getBoundingClientRect().width > room && px > 12) { px -= 1; sp.style.fontSize = px + 'px'; }
    camSize[f[2]] = px; }
  sc.forEach(el => el.style.display = 'none');
}
function sceneAt(t) { let i = 0; for (let k = 0; k < SCENES.length; k++) if (t >= SCENES[k]) i = k; return i; }
function lastIdx(arr, t) { let m = -1; for (let k = 0; k < arr.length; k++) if (t >= arr[k]) m = k; return m; }
const plates = [...document.querySelectorAll('.plate')];
const RGB = a => a > 0.01 ? (-6*a).toFixed(1) + 'px 0 rgba(255,45,120,.85),' + (6*a).toFixed(1) + 'px 0 rgba(63,242,224,.75)' : 'none';
function setCam(i, f, age) {
  const c = E('cam' + i);
  c.querySelector('.fa').style.backgroundImage = 'url(' + f[0] + ')';
  c.querySelector('.fb').style.backgroundImage = 'url(' + f[1] + ')';
  const sp = c.querySelector('.cn span'); sp.textContent = f[2]; sp.style.fontSize = (camSize[f[2]] || 30) + 'px';
  c.querySelector('.cl').textContent = 'CAM 0' + (i + 1) + ' · ' + f[3];
  c.querySelector('.cut').style.opacity = (age < 0.12 ? 0.8 * (1 - age / 0.12) : 0).toFixed(3);
  const z = 112 - 12 * ease(age / 0.5);
  c.querySelector('.fa').style.backgroundSize = c.querySelector('.fb').style.backgroundSize = 'auto ' + z.toFixed(1) + '%%';
}

window.__seek = function (t) {
  t = clamp(t, 0, DUR);
  const i = sceneAt(t), t0 = SCENES[i], t1 = i + 1 < SCENES.length ? SCENES[i + 1] : DUR;
  const S = t - t0, e = energy(t);
  document.querySelectorAll('.scene').forEach((el, k) => el.style.display = k === i ? 'block' : 'none');
  const cutAge = Math.min(...ALLCUTS.map(c => t >= c ? t - c : 99));
  const tear = cutAge < 0.16 ? 1 - cutAge / 0.16 : 0;

  plates.forEach((p, k) => {
    const on = +p.dataset.scene === i;
    p.style.opacity = on ? '1' : '0';
    if (!on) return;
    const u = clamp((t - t0) / (t1 - t0), 0, 1);
    const jit = tear * (hash(Math.floor(t * 30)) - 0.5) * 60;
    p.style.transform = 'scale(' + (1.08 + 0.10 * u + 0.02 * e).toFixed(4) + ') translateX(' + jit.toFixed(1) + 'px)';
    p.style.filter = (i === 0 || i === 2) ? 'saturate(.55) contrast(1.15) brightness(.9)' : 'saturate(1.2) contrast(1.06)';
  });
  E('tint').style.opacity = (i === 0 || i === 2 ? 0.35 : 0).toFixed(2);
  E('flash').style.opacity = (cutAge < 0.06 ? 0.35 * (1 - cutAge / 0.06) : 0).toFixed(3);
  // the tear: three bands at hashed heights, pink and cyan, only for a few frames after a cut
  ['t1','t2','t3'].forEach((id, k) => {
    const el = E(id), seed = Math.floor(t * 24) * 3 + k;
    el.style.opacity = (tear * 0.55).toFixed(3);
    el.style.top = (200 + hash(seed) * 1500).toFixed(0) + 'px';
    el.style.height = (6 + hash(seed + 7) * 40).toFixed(0) + 'px';
    el.style.background = k %% 2 ? 'rgba(63,242,224,.5)' : 'rgba(255,45,120,.55)';
    el.style.transform = 'translateX(' + ((hash(seed + 3) - 0.5) * 120).toFixed(0) + 'px)';
  });
  for (const el of document.querySelectorAll('.scene .h')) el.style.textShadow = RGB(Math.max(tear, 0.12 * e));
  E('grain').style.transform = 'translate(' + ((t * 137) %% 40 - 20).toFixed(1) + 'px,' + ((t * 91) %% 40 - 20).toFixed(1) + 'px)';
  E('scan').style.backgroundPosition = '0 ' + ((t * 40) %% 5).toFixed(1) + 'px';
  // the HUD: a running timecode from 17:30 and a blinking REC
  const fr = Math.floor(t * 30), sec = Math.floor(t);
  E('htc').textContent = H0 + ':' + String(sec).padStart(2, '0') + ':' + String(fr %% 30).padStart(2, '0');
  E('hrec').firstChild.style.opacity = (Math.floor(t * 2) %% 2 ? 0.25 : 1);
  E('hcam').textContent = ['CAM 01 · GATE', 'CAM 02 · TARGET', 'CAM 03 · COURTS', 'CAM 04 · VAULT', 'CAM 05 · LIVE'][i];
  const pulse = 1 + 0.05 * e;

  if (i === 0) {
    enter(E('s1k'), (S - 0.15) / 0.4, 10);
    E('s1k').style.opacity = (S < 1.0 ? (Math.floor(S * 8) %% 2 ? 0.35 : 1) : 1) * clamp(S / 0.15, 0, 1);
    slam(E('s1a'), (S - 0.90) / 0.25);
    slam(E('s1t'), (S - 1.35) / 0.25);
    enter(E('s1logo'), (S - 1.90) / 0.5, 20);
  } else if (i === 1) {
    enter(E('s2k'), S / 0.4, 12);
    slam(E('s2b'), (S - 0.05) / 0.25);
    const m = Math.max(0, lastIdx(LOCKS, t)), h = HUNT[m], age = t - LOCKS[m];
    const f = E('s2f');
    f.style.backgroundImage = 'url(' + h[0] + ')';
    f.style.backgroundSize = 'auto ' + (126 - 26 * ease(age / 0.6) + 2 * e).toFixed(2) + '%%';
    f.style.opacity = clamp(age / 0.08, 0, 1).toFixed(3);
    f.style.borderColor = age > 0.45 ? '#FF2D78' : '#F6EAD3';
    // the reticle locks: it closes in and stops turning (an SVG-internal transform: no layout)
    const lk = ease(age / 0.45);
    E('ret').setAttribute('transform', 'translate(50 38) rotate(' + (90 * (1 - lk)).toFixed(1) + ') scale(' + (1.6 - 0.6 * lk).toFixed(3) + ') translate(-50 -38)');
    E('ret').setAttribute('stroke', age > 0.45 ? '#FF2D78' : '#3FF2E0');
    const tg = E('s2tag'); tg.textContent = h[2]; tg.style.opacity = (age > 0.45 ? 1 : 0);
    E('s2nn').textContent = h[1]; E('s2pp').textContent = h[3];
    E('s2n').style.opacity = clamp((age - 0.25) / 0.12, 0, 1).toFixed(3);
    E('s2p').style.opacity = clamp((age - 0.40) / 0.12, 0, 1).toFixed(3);
    enter(E('s2c'), (S - 3.2) / 0.5, 12);
  } else if (i === 2) {
    enter(E('s3k'), S / 0.4, 12);
    slam(E('s3b'), (S - 0.05) / 0.25);
    const m = lastIdx(CAMS, t);
    for (let c = 0; c < 4; c++) {
      // camera c shows pair c until its first cut; cut k replaces camera k%%4 with pair 4+k
      let idx = c, at = SCENES[2] + 0.15 + c * 0.12;
      for (let k = 0; k <= m; k++) if (k %% 4 === c) { idx = 4 + k; at = CAMS[k]; }
      const age = t - at;
      const cam = E('cam' + c);
      cam.style.opacity = clamp(age / 0.1, 0, 1).toFixed(3);
      setCam(c, FEED[idx], Math.max(0, age));
    }
  } else if (i === 3) {
    enter(E('s4k'), S / 0.4, 12);
    const m = Math.max(0, lastIdx(SLAMS, t));
    E('s4ww').textContent = E('s4ww').dataset.alts ? JSON.parse(E('s4ww').dataset.alts)[m] : '';
    slam(E('s4w'), (t - SLAMS[m]) / 0.22);
    E('s4w').querySelector('em') ;
    const nu = (S - 1.9) / 0.9;
    E('s4n').style.opacity = clamp(nu * 3, 0, 1).toFixed(3);
    E('s4n').textContent = Math.round(POOL * inout(nu));
    E('s4n').style.transform = 'scale(' + (1 + 0.02 * e).toFixed(4) + ')';
    enter(E('s4u'), (S - 2.1) / 0.4, 12);
    enter(E('s4r'), (S - 2.35) / 0.4, 12);
  } else {
    enter(E('s5live'), S / 0.4, 16);
    E('s5live').firstChild.style.transform = 'scale(' + pulse.toFixed(4) + ')';
    slam(E('s5b'), (S - 0.25) / 0.25);
    enter(E('s5c'), (S - 0.9) / 0.4, 12);
    enter(E('s5logo'), (S - 1.2) / 0.5, 20);
    enter(E('s5f'), (S - 1.6) / 0.4, 12);
  }
};
document.querySelectorAll('.scene').forEach(el => el.style.display = 'block');
Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => { fitAll(); window.__seek(0); window.__ready = true; });
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "beats": json.dumps(BEATS), "hero": json.dumps(HERO),
       "locks": json.dumps(LOCKS), "cams": json.dumps(CAMS), "slams": json.dumps(SLAMS),
       "hunt": json.dumps(hunted), "feed": json.dumps(cams), "pool": pool,
       "h0": json.dumps(f"{hh:02d}:{mm:02d}")}

    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — the recon</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "bpm": BPM, "scenes": SCENES, "beats": BEATS, "hero": HERO,
               "montage": sorted(LOCKS[1:] + CAMS + SLAMS[1:]),
               "wav": os.path.join(SP, "video", "heist-recon.wav")}, open(CUT, "w"))

    caps = os.path.join(HERE, "brand", "heist", "nights", f"ep{k + 1:02d}", "RECON-CAPTION.txt")
    os.makedirs(os.path.dirname(caps), exist_ok=True)
    names = " · ".join(h[1].title() for h in hunted)
    open(caps, "w", encoding="utf-8").write(
        f"""{S['name']} — {ep['code']} THE RECON story
{'=' * 54}

— WHATSAPP / STORY —

🔴 LIVE NOW · {ep['code']} · {ep['title'].upper()}
{nteams} crews. {ngroups} groups. One crown.
The champions are back — {names} — and everyone is coming for them.

Every score, live: https://{S['host']}

— INSTAGRAM —

{ep['code']} · {ep['title']}. {nteams} crews, {ngroups} groups, one crown. Past champions {names} are back with new partners. Who takes it tonight? Follow every score at {S['host']}.

#urbanplayground #padel #oman #muscat #muscatheist
""")
    print(f"built {OUT}  {len(page)/1024:.0f}KB · {ep['code']} {ep['title']} · {nteams} teams")
    print("  hunted:", ", ".join(f"{h[1]} ({h[3]})" for h in hunted))
    print("  feed:", ", ".join(c[2] for c in cams))


if __name__ == "__main__":
    main()
