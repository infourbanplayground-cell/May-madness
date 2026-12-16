# -*- coding: utf-8 -*-
"""Muscat Heist — SAFE CRACK, a live story for a night in play. 1080x1920, 18s, 128 bpm.

The owner, 16 Dec 2026 ("make it cool and different, always change it up"):
not the camera feed (recon) and not the blueprint (briefing). Gunmetal and
gold: a combination dial spins and clicks open, every crew sits behind a
safe-deposit door that slides open, the champions stand on gold bars, red
laser tripwires mark the three rules, and the vault door swings open.

   0.0  the dial     a combination dial spins and clicks · EP.0N · THE VAULT
   3.2  the boxes    every pair tonight behind a deposit-box door, group by group
   7.4  the gold     past champions playing tonight, one gold bar each (titles counted)
  11.4  the lasers   +2 in by 6 PM · win your group · crack the knockout
  14.8  the door     the vault door swings open · LIVE NOW · WHO CRACKS IT?

  STATE=<state.json> PORTRAITS=<dir> python3.13 build-heist-vault-video.py
  CUT=$SP/heist-vault.cut.json python3.13 build-heist-audio.py
  PAGE=heist-vault.html NAME=heist-vault WAV=heist-vault.wav node record-heist-video.mjs
"""
import base64, datetime, html, io, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "heist-vault.html")
CUT = os.path.join(SP, "heist-vault.cut.json")
W, H = 1080, 1920
DUR, BPM = 18.0, 128.0
SPB = 60.0 / BPM
SCENES = [0.0, 3.2, 7.4, 11.4, 14.8]
BEATS = [round(k * SPB, 3) for k in range(int(DUR / SPB) + 1) if k * SPB < DUR]
CLICKS = [0.55, 1.15, 1.75]                       # the dial lands on three numbers
GOLD = [7.4 + 0.3, 7.4 + 0.3 + 2.5 * SPB, 7.4 + 0.3 + 5 * SPB]
LASERS = [11.4 + 0.45, 11.4 + 0.45 + 2 * SPB, 11.4 + 0.45 + 4 * SPB]


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def face(path, box=(260, 330)):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail(box)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=80)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def first(name):
    w = (name or "?").split()
    return w[0] if len(w) == 1 or len(w[0]) > 3 else " ".join(w[:2])


def main():
    S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
    st = json.load(open(os.environ.get("STATE") or os.path.join(SP, "he-now.json")))
    st = st.get("state", st)
    pdir = os.environ.get("PORTRAITS") or os.path.join(SP, "ep05p")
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
    ep = S["episodes"][k]
    by = {p["id"]: p for p in st["players"]}
    nm = lambda pid: (by.get(pid) or {}).get("name", "?")
    have = lambda pid: os.path.exists(os.path.join(pdir, pid + ".jpg"))
    noface = durl(os.path.join(HERE, "brand", "heist", "heist-noface.jpg"), "image/jpeg")
    pic = lambda pid, box=(260, 330): face(os.path.join(pdir, pid + ".jpg"), box) if have(pid) else noface
    teams = sorted(sess["teams"], key=lambda t: (t.get("group") or "", t["id"]))
    team_of = {pid: t for t in teams for pid in (t["p1Id"], t["p2Id"])}
    groups = sorted({t.get("group") for t in teams})

    # the gold: every past champion playing tonight, titles counted, most first
    titles = {}
    for j, d in enumerate(S["nights"][:k]):
        ps = next((s for s in st["sessions"] if s["date"] == d), None)
        fin = ((ps or {}).get("bracket") or {}).get("final") or {}
        if not fin.get("winner"):
            continue
        wt = next(t for t in ps["teams"] if t["id"] == (fin["team1Id"] if fin["winner"] == "team1" else fin["team2Id"]))
        for pid in (wt["p1Id"], wt["p2Id"]):
            titles.setdefault(pid, []).append(S["episodes"][j]["code"])
    gold = []
    for pid, eps in sorted(titles.items(), key=lambda x: (-len(x[1]), x[1][-1]), reverse=False):
        t = team_of.get(pid)
        if not t or not have(pid):
            continue
        mate = t["p2Id"] if t["p1Id"] == pid else t["p1Id"]
        gold.append([pic(pid, (420, 520)), first(nm(pid)).upper(), len(eps), " · ".join(eps), "with " + first(nm(mate))])
    gold = gold[:3]
    if len(gold) < 3:
        raise SystemExit(f"only {len(gold)} past champions with portraits tonight")

    esc = html.escape
    boxes = []
    for gi, g in enumerate(groups):
        for ri, t in enumerate([t for t in teams if t.get("group") == g]):
            n = len(boxes)
            boxes.append(
                f'<div class="box" data-k="{n}" style="grid-column:{gi + 1};grid-row:{ri + 2}">'
                f'<div class="pp"><i style="background-image:url({pic(t["p1Id"])})"></i><i style="background-image:url({pic(t["p2Id"])})"></i></div>'
                f'<div class="bn"><span class="bnn">{esc(first(nm(t["p1Id"])).upper())}</span><span class="bnn">{esc(first(nm(t["p2Id"])).upper())}</span></div>'
                f'<div class="door" id="door{n}"><b>{n + 1:03d}</b><i></i></div></div>')
    heads = "".join(f'<div class="gh" style="grid-column:{i + 1};grid-row:1">GROUP {esc(g)}</div>' for i, g in enumerate(groups))
    bars = "".join(
        f'<div class="bar" id="bar{i}"><div class="bph" style="background-image:url({g[0]})"></div>'
        f'<div class="ingot"><div class="bname"><span class="fitb">{esc(g[1])}</span></div>'
        f'<div class="bt">{"×" + str(g[2]) + " CHAMPION" if g[2] > 1 else "CHAMPION"}</div><div class="be">{esc(g[3])}</div><div class="bw">{esc(g[4])}</div></div></div>'
        for i, g in enumerate(gold))
    ticks = "".join(
        f'<line x1="0" y1="-{460 if n % 5 == 0 else 478}" x2="0" y2="-500" transform="rotate({n * 3.6})" stroke-width="{6 if n % 5 == 0 else 3}"/>'
        for n in range(100))
    nums = "".join(
        f'<text x="0" y="-405" transform="rotate({n * 36})" text-anchor="middle">{n * 10}</text>' for n in range(10))
    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    nteams = len(teams)
    ncols = len(groups)

    style = f"""
{bundle()}
:root{{--steel:#1B1F25;--steel2:#0C0E12;--line:#3A414C;--hi:#8D97A6;--gold:#FFC24A;--gold2:#E8A23A;--cream:#F6EAD3;
  --red:#FF2D4F;--pink:#FF2D78;--mist:#C7CEDA}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--steel2);color:var(--cream);font-family:'Archivo',sans-serif}}
#metal{{position:absolute;inset:0;z-index:0;
  background:repeating-linear-gradient(90deg,rgba(255,255,255,.025) 0 2px,transparent 2px 5px),
  radial-gradient(120% 70% at 50% 35%,#2A3039,#0C0E12 75%)}}
#rivets{{position:absolute;inset:0;z-index:1;pointer-events:none;
  background-image:radial-gradient(circle,rgba(141,151,166,.35) 0 5px,transparent 6px);background-size:180px 180px;background-position:60px 60px;opacity:.35}}
#sheen{{position:absolute;inset:-200px;z-index:2;pointer-events:none;background:linear-gradient(105deg,transparent 40%,rgba(255,236,200,.10) 50%,transparent 60%)}}
#flash{{position:absolute;inset:0;z-index:6;background:#FFE6A8;opacity:0;pointer-events:none}}
#grain{{position:absolute;inset:-40px;z-index:7;opacity:.09;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:.95;color:var(--cream);text-shadow:0 4px 0 rgba(0,0,0,.45)}}
.h em{{font-style:normal;background:linear-gradient(180deg,#FFE29A,#FFC24A 45%,#C9862B);-webkit-background-clip:text;background-clip:text;color:transparent}}
.fitspan,.fitb{{display:inline-block;white-space:nowrap}}
.kick{{font-size:28px;color:var(--gold)}}
.logo{{display:block;margin:0 auto;height:auto}}
/* 1 · the dial */
#dial{{position:absolute;left:90px;top:330px;width:900px;height:900px}}
#dial svg{{width:100%;height:100%;overflow:visible}}
#dial .face{{fill:url(#steelg);stroke:#4B5361;stroke-width:8}}
#dial line{{stroke:#C7CEDA}}
#dial text{{fill:#C7CEDA;font-family:'JetBrains Mono',monospace;font-size:40px;font-weight:500}}
#dial .knob{{fill:url(#knobg);stroke:#6B7584;stroke-width:6}}
#dial .mark{{fill:var(--red)}}
#s1k{{top:250px}}
#s1a{{top:1270px;font-size:120px}}
#s1t{{top:1400px;font-size:150px}}
#s1c{{top:1600px;font-size:28px;color:var(--mist)}}
/* 2 · the boxes */
#s2k{{top:230px}} #s2b{{top:280px;font-size:130px}}
#s2grid{{top:470px;left:36px;right:36px;display:grid;grid-template-columns:repeat({ncols},minmax(0,1fr));gap:14px}}
.gh{{font-family:'JetBrains Mono',monospace;font-size:22px;letter-spacing:.2em;color:var(--gold);text-align:center;padding-bottom:6px;border-bottom:2px solid rgba(255,194,74,.55)}}
.box{{position:relative;min-width:0;background:#11141A;border:3px solid #4B5361;border-radius:10px;padding:8px;overflow:hidden;box-shadow:inset 0 0 0 2px #0A0C10}}
.box .pp{{display:flex;gap:4px;height:170px}}
.box .pp i{{flex:1;background-size:cover;background-position:center 0%;border-radius:4px}}
.box .bn{{display:flex;flex-direction:column;align-items:center;padding-top:8px}}
.box .bnn{{font-weight:800;font-stretch:90%;font-size:22px;line-height:1.12;color:var(--cream);white-space:nowrap}}
.door{{position:absolute;inset:0;background:linear-gradient(160deg,#5E6775,#2B3039 55%,#3E4550);display:flex;align-items:center;justify-content:center;
  border-radius:6px;clip-path:inset(0 0 0 0)}}
.door b{{font-family:'JetBrains Mono',monospace;font-size:30px;letter-spacing:.12em;color:#C7CEDA;padding:6px 14px;border:2px solid #8D97A6;border-radius:6px;background:#1B1F25}}
.door i{{position:absolute;right:16px;top:50%;width:18px;height:56px;margin-top:-28px;border-radius:9px;background:#C7CEDA}}
/* 3 · the gold */
#s3k{{top:230px}} #s3b{{top:280px;font-size:140px}}
#s3row{{top:500px;left:30px;right:30px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}}
.bar{{min-width:0}}
.bar .bph{{height:470px;background-size:cover;background-position:center 0%;border-radius:14px 14px 0 0;border:4px solid #C9862B;border-bottom:none}}
.ingot{{position:relative;padding:18px 10px 20px;text-align:center;border-radius:0 0 14px 14px;
  background:linear-gradient(180deg,#FFE29A,#FFC24A 40%,#C9862B);color:#2A1A06;box-shadow:0 18px 40px rgba(0,0,0,.55)}}
.bname{{font-weight:800;font-stretch:100%;font-size:46px;line-height:1;overflow:hidden}}
.bt{{font-family:'JetBrains Mono',monospace;font-weight:700;font-size:20px;letter-spacing:.12em;margin-top:10px}}
.be{{font-family:'JetBrains Mono',monospace;font-size:18px;letter-spacing:.08em;margin-top:6px;opacity:.8}}
.bw{{font-family:'JetBrains Mono',monospace;font-size:18px;text-transform:uppercase;letter-spacing:.06em;margin-top:4px;opacity:.8}}
#s3c{{top:1300px;font-size:30px;color:var(--mist)}}
/* 4 · the lasers */
#s4k{{top:380px}} #s4b{{top:440px;font-size:150px}}
#s4list{{top:760px}}
.las{{position:relative;padding:40px 0 30px}}
.beam{{position:absolute;left:0;right:0;top:0;height:6px;background:var(--red);box-shadow:0 0 18px var(--red),0 0 40px rgba(255,45,79,.6);transform-origin:left center}}
.lt{{font-weight:800;font-stretch:112%;font-size:64px;text-transform:uppercase;color:var(--cream);white-space:nowrap}}
.lt small{{display:block;font-family:'JetBrains Mono',monospace;font-weight:500;font-size:24px;letter-spacing:.16em;color:var(--red);margin-bottom:8px}}
.las[data-gold] .lt{{color:var(--gold)}}
.las[data-gold] small{{color:var(--gold)}}
#s4c{{top:1500px;font-size:28px;color:var(--mist)}}
/* 5 · the door */
#vdoor{{position:absolute;left:90px;top:720px;width:900px;height:900px;border-radius:50%;
  background:radial-gradient(circle at 50% 50%,#3E4550 0 26%,#2B3039 27% 60%,#4B5361 61% 64%,#1B1F25 65% 100%);
  border:14px solid #5E6775;box-shadow:0 0 0 10px #1B1F25,0 30px 80px rgba(0,0,0,.6)}}
#vdoor i{{position:absolute;left:50%;top:50%;width:520px;height:30px;margin:-15px 0 0 -260px;background:#8D97A6;border-radius:15px}}
#vdoor i+i{{transform:rotate(60deg)}} #vdoor i+i+i{{transform:rotate(120deg)}}
#glow{{position:absolute;left:90px;top:720px;width:900px;height:900px;border-radius:50%;
  background:radial-gradient(circle,#FFF1C6 0,#FFC24A 35%,rgba(255,194,74,0) 70%);opacity:0}}
#s5live{{top:250px}}
.live{{display:inline-flex;align-items:center;gap:16px;padding:14px 30px;border-radius:999px;background:var(--pink);color:#0C0E12;font-weight:800;font-stretch:112%;font-size:40px;letter-spacing:.06em}}
.dot{{width:22px;height:22px;border-radius:50%;background:#0C0E12}}
#s5b{{top:390px;font-size:190px;line-height:1.05}}
#s5c{{top:850px;font-size:30px;color:var(--cream)}}
#s5logo{{top:1050px}} #s5logo img{{width:500px}}
#s5f{{top:1560px;font-size:34px;color:var(--cream);letter-spacing:.12em}}
"""
    body = f"""
<div id="metal"></div><div id="rivets"></div><div id="sheen"></div><div id="flash"></div>
<div class="scene" id="sc1">
  <div class="blk c mono kick" id="s1k">{esc(ep['code'])} of {len(S['nights']):02d} · {nteams} crews tonight</div>
  <div id="dial"><svg viewBox="-520 -520 1040 1040">
    <defs><radialGradient id="steelg"><stop offset="0" stop-color="#3E4550"/><stop offset="1" stop-color="#15181D"/></radialGradient>
      <radialGradient id="knobg"><stop offset="0" stop-color="#8D97A6"/><stop offset="1" stop-color="#2B3039"/></radialGradient></defs>
    <circle class="face" r="510"/>
    <g id="dialrot">{ticks}</g>
    <polygon class="mark" points="-22,-530 22,-530 0,-490"/>
    <circle class="knob" r="250"/><circle r="70" fill="#1B1F25" stroke="#6B7584" stroke-width="6"/>
  </svg></div>
  <div class="blk c h" id="s1a"><span class="fitspan">{esc(ep['code'])}</span></div>
  <div class="blk c h" id="s1t"><span class="fitspan"><em>{esc(ep['title'].upper())}</em></span></div>
  <div class="blk c mono" id="s1c">Tonight · {esc(S['venue'])}</div>
</div>
<div class="scene" id="sc2">
  <div class="blk c mono kick" id="s2k">Safe-deposit boxes · {len(groups)} groups</div>
  <div class="blk c h" id="s2b"><span class="fitspan">{nteams} <em>CREWS</em></span></div>
  <div class="blk" id="s2grid">{heads}{''.join(boxes)}</div>
</div>
<div class="scene" id="sc3">
  <div class="blk c mono kick" id="s3k">Already cracked one</div>
  <div class="blk c h" id="s3b"><span class="fitspan">THE <em>GOLD</em></span></div>
  <div class="blk" id="s3row">{bars}</div>
  <div class="blk c mono" id="s3c">Champions back for more</div>
</div>
<div class="scene" id="sc4">
  <div class="blk c mono kick" id="s4k">Security · three lines</div>
  <div class="blk c h" id="s4b"><span class="fitspan">THE <em>CODE</em></span></div>
  <div class="blk" id="s4list">
    <div class="las" data-gold=""><div class="beam"></div><div class="lt"><small>New · every night</small>In by 6 PM · +2</div></div>
    <div class="las"><div class="beam"></div><div class="lt"><small>Line two</small>Win your group</div></div>
    <div class="las"><div class="beam"></div><div class="lt"><small>Line three</small>Crack the knockout</div></div>
  </div>
  <div class="blk c mono" id="s4c">Tonight's champions · {S['voucher']} OMR each</div>
</div>
<div class="scene" id="sc5">
  <div id="glow"></div><div id="vdoor"><i></i><i></i><i></i></div>
  <div class="blk c" id="s5live"><span class="live"><span class="dot"></span>LIVE NOW</span></div>
  <div class="blk c h" id="s5b"><span class="fitspan">WHO</span><br><span class="fitspan"><em>CRACKS IT?</em></span></div>
  <div class="blk c mono" id="s5c">{esc(ep['code'])} · {esc(ep['title'])} · every score live</div>
  <div class="blk" id="s5logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c mono" id="s5f">{esc(S['host'])}</div>
</div>
<div id="grain"></div>
"""
    js = """
<script>
const DUR = %(dur)s, SCENES = %(scenes)s, CLICKS = %(clicks)s, GOLD = %(gold)s, LASERS = %(lasers)s, SPB = %(spb)s;
window.__dur = DUR; window.__scenes = SCENES;
const E = id => document.getElementById(id);
const clamp = (x,a,b) => x < a ? a : x > b ? b : x;
const ease = u => 1 - Math.pow(1 - clamp(u,0,1), 3);
const back = u => { u = clamp(u,0,1); const c = 1.7; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
function enter(el, u, rise) { const e = ease(u); el.style.opacity = clamp(u * 1.6, 0, 1).toFixed(3);
  el.style.transform = 'translateY(' + ((1 - e) * (rise === undefined ? 30 : rise)).toFixed(2) + 'px)'; }
function stamp(el, u) { el.style.opacity = clamp(u * 3, 0, 1).toFixed(3);
  el.style.transform = u < 1 ? 'scale(' + (1 + 0.3 * (1 - ease(u))).toFixed(4) + ')' : 'none'; }
const CUTS = [...SCENES, ...CLICKS, ...GOLD, ...LASERS];
function fitAll() {
  const sc = [...document.querySelectorAll('.scene')];
  sc.forEach(el => el.style.display = 'block');
  for (const s of document.querySelectorAll('.fitspan')) {
    const box = s.closest('.blk'), room = box.clientWidth; let px = parseFloat(getComputedStyle(box).fontSize);
    while (s.getBoundingClientRect().width > room && px > 10) { px -= 2; box.style.fontSize = px + 'px'; }
    if (px <= 10) throw new Error('fit: ' + box.id);
  }
  for (const s of document.querySelectorAll('.fitb')) {
    const box = s.parentElement, room = box.clientWidth; let px = 46;
    while (s.getBoundingClientRect().width > room && px > 14) { px -= 1; box.style.fontSize = px + 'px'; }
  }
  const ns = [...document.querySelectorAll('.bnn')]; let px = 22;
  const over = () => ns.some(n => n.getBoundingClientRect().width > n.parentElement.clientWidth);
  while (over() && px > 12) { px -= 1; ns.forEach(n => n.style.fontSize = px + 'px'); }
  for (const s of document.querySelectorAll('.lt')) { let p = 64;
    while (s.scrollWidth > s.clientWidth && p > 20) { p -= 2; s.style.fontSize = p + 'px'; } }
  sc.forEach(el => el.style.display = 'none');
}
function sceneAt(t) { let i = 0; for (let k = 0; k < SCENES.length; k++) if (t >= SCENES[k]) i = k; return i; }
// the dial: spin right, click, back left, click, right, click — then hold
function dialAngle(t) {
  const stops = [[0, 0], [CLICKS[0], 290], [CLICKS[1], 140], [CLICKS[2], 400], [3.2, 400]];
  for (let k = 1; k < stops.length; k++) if (t <= stops[k][0]) {
    const [t0, a0] = stops[k - 1], [t1, a1] = stops[k]; return a0 + (a1 - a0) * ease((t - t0) / (t1 - t0));
  }
  return 400;
}
window.__seek = function (t) {
  t = clamp(t, 0, DUR);
  const i = sceneAt(t), S = t - SCENES[i];
  document.querySelectorAll('.scene').forEach((el, k) => el.style.display = k === i ? 'block' : 'none');
  const cutAge = Math.min(...CUTS.map(c => t >= c ? t - c : 99));
  E('flash').style.opacity = (cutAge < 0.07 ? 0.16 * (1 - cutAge / 0.07) : 0).toFixed(3);
  E('sheen').style.transform = 'translateX(' + (((t * 260) %% 2600) - 1300).toFixed(0) + 'px)';
  E('grain').style.transform = 'translate(' + ((t * 137) %% 40 - 20).toFixed(1) + 'px,' + ((t * 91) %% 40 - 20).toFixed(1) + 'px)';
  if (i === 0) {
    enter(E('s1k'), S / 0.4, 10);
    E('dialrot').setAttribute('transform', 'rotate(' + dialAngle(t).toFixed(2) + ')');
    const kick = Math.max(0, ...CLICKS.map(c => t >= c && t - c < 0.12 ? 1 - (t - c) / 0.12 : 0));
    E('dial').style.transform = 'scale(' + (1 + 0.012 * kick).toFixed(4) + ')';
    stamp(E('s1a'), (S - 1.95) / 0.22);
    stamp(E('s1t'), (S - 2.25) / 0.22);
    enter(E('s1c'), (S - 2.5) / 0.4, 10);
  } else if (i === 1) {
    enter(E('s2k'), S / 0.4, 10); stamp(E('s2b'), (S - 0.05) / 0.22);
    document.querySelectorAll('.gh').forEach((el, k) => enter(el, (S - 0.3 - k * 0.08) / 0.3, 8));
    document.querySelectorAll('.box').forEach(el => {
      const k = +el.dataset.k, u = (S - 0.55 - k * 0.11) / 0.35;
      el.style.opacity = clamp((S - 0.35 - k * 0.11) / 0.15, 0, 1).toFixed(3);
      // the door slides open sideways — a clip, not a transform, so nothing leaves its box
      E('door' + k).style.clipPath = 'inset(0 0 0 ' + (100 * ease(u)).toFixed(1) + '%%)';
    });
  } else if (i === 2) {
    enter(E('s3k'), S / 0.4, 10); stamp(E('s3b'), (S - 0.05) / 0.22);
    GOLD.forEach((G, k) => {
      const age = t - G, el = E('bar' + k);
      el.style.opacity = clamp(age / 0.1, 0, 1).toFixed(3);
      el.style.transform = age < 0.45 ? 'translateY(' + ((1 - back(age / 0.45)) * -120).toFixed(1) + 'px)' : 'none';
    });
    enter(E('s3c'), (t - GOLD[2] - 0.7) / 0.4, 10);
  } else if (i === 3) {
    enter(E('s4k'), S / 0.4, 10); stamp(E('s4b'), (S - 0.05) / 0.22);
    document.querySelectorAll('.las').forEach((el, k) => {
      const age = t - LASERS[k];
      el.querySelector('.beam').style.transform = 'scaleX(' + ease(age / 0.25).toFixed(3) + ')';
      el.querySelector('.beam').style.opacity = (age < 0 ? 0 : 0.85 + 0.15 * Math.sin(t * 40)).toFixed(3);
      enter(el.querySelector('.lt'), (age - 0.1) / 0.3, 14);
    });
    enter(E('s4c'), (t - LASERS[2] - 0.5) / 0.4, 10);
  } else {
    const o = ease((S - 0.15) / 1.0);
    E('vdoor').style.transform = 'perspective(1800px) rotateY(' + (-78 * o).toFixed(2) + 'deg)';
    E('vdoor').style.transformOrigin = 'left center';
    E('vdoor').style.opacity = (1 - 0.35 * o).toFixed(3);
    E('glow').style.opacity = (0.9 * o).toFixed(3);
    enter(E('s5live'), (S - 0.5) / 0.4, 16);
    stamp(E('s5b'), (S - 0.8) / 0.22);
    enter(E('s5c'), (S - 1.2) / 0.4, 12);
    enter(E('s5logo'), (S - 1.5) / 0.5, 20);
    enter(E('s5f'), (S - 1.9) / 0.4, 12);
  }
};
document.querySelectorAll('.scene').forEach(el => el.style.display = 'block');
Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => { fitAll(); window.__seek(0); window.__ready = true; });
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "clicks": json.dumps(CLICKS), "gold": json.dumps(GOLD),
       "lasers": json.dumps(LASERS), "spb": SPB}
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — safe crack</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "bpm": BPM, "scenes": SCENES, "beats": BEATS, "hero": SCENES,
               "montage": sorted(CLICKS + GOLD[1:] + LASERS), "wav": os.path.join(SP, "video", "heist-vault.wav")}, open(CUT, "w"))
    print(f"built {OUT}  {len(page)/1024:.0f}KB · {ep['code']} · {nteams} teams · gold " + ", ".join(f"{g[1]} x{g[2]}" for g in gold))


if __name__ == "__main__":
    main()
