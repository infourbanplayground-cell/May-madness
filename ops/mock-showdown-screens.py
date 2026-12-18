# -*- coding: utf-8 -*-
"""SHOWDOWN (Vol.11) — how the APP looks in the owner's pixel-fighter
direction (18 Dec 2026, "I want a theme like this next season", "a mock up of
how it looks like", then "can you enhance the look"). Six 1080x1920 boards:
the phone home, the big screen with live scores as HEALTH BARS, the K.O.
takeover (the owner's own Majdi art), PRESS START check-in (+2 by 6 PM), the
tournament bracket, and HERE COMES A NEW CHALLENGER for a first-timer.

The look: the pixel Muscat stage behind every screen, the chrome SHOWDOWN
logo, panels with STEPPED pixel corners and a hard drop, segmented health
bars with a damage trail, the score in a K.O.-style badge between them, a
sunburst behind K.O.!, and a CRT finish (scanlines + vignette).

Faces are pixelated Heist portraits (stand-ins). Every name, score and figure
is ILLUSTRATIVE.

  python3.13 ops/mock-showdown-screens.py && \
  OUT=brand/themes-vol11/pixel FACE=P2P IDS=sd-home,sd-wall,sd-ko,sd-start,sd-bracket,sd-new node ops/render-mock-showdown.mjs
"""
import importlib.util
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mp", os.path.join(HERE, "mock-showdown-pixel.py"))
mp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mp)
px, art, CSS, SP, enc, A = mp.px, mp.art, mp.CSS, mp.SP, mp.enc, mp.A

KO3 = art("px-ko-majdi.jpg")
KO3_P = art("px-ko-majdi.jpg", box=(240, 190, 1000, 941))      # Majdi, standing
STAGE = art("showdown-stage.jpg")
KO_STAGE = art("px-ko-2.jpg", box=(700, 0, 1672, 941))
LOGO = enc(Image.open(os.path.join(A, "showdown-logo-cut.png")).convert("RGBA").resize((900, 450), Image.LANCZOS), "PNG")


def P(name, cells=30, out=180):
    return px(name, cells, out)


STEP = ("polygon(0 {s2},{s} {s2},{s} {s},{s2} {s},{s2} 0,calc(100% - {s2}) 0,calc(100% - {s2}) {s},calc(100% - {s}) {s},"
        "calc(100% - {s}) {s2},100% {s2},100% calc(100% - {s2}),calc(100% - {s}) calc(100% - {s2}),calc(100% - {s}) calc(100% - {s}),"
        "calc(100% - {s2}) calc(100% - {s}),calc(100% - {s2}) 100%,{s2} 100%,{s2} calc(100% - {s}),{s} calc(100% - {s}),{s} calc(100% - {s2}),0 calc(100% - {s2}))")

EXTRA = f"""
.crt{{position:absolute;inset:0;z-index:85;pointer-events:none;
  background:radial-gradient(ellipse at 50% 45%,transparent 55%,rgba(0,0,0,.55) 100%)}}
.scan{{background:repeating-linear-gradient(0deg,rgba(0,0,0,.18) 0 2px,transparent 2px 5px)}}
.bgs{{position:absolute;inset:0;z-index:0;overflow:hidden}}
.bgs img{{width:100%;height:100%;object-fit:cover;image-rendering:pixelated}}
.logo{{position:absolute;left:0;right:0;z-index:40;display:flex;justify-content:center}}
.logo img{{filter:drop-shadow(0 10px 0 rgba(0,0,0,.6))}}
.pw{{position:absolute;z-index:10;filter:drop-shadow(8px 8px 0 #000)}}
.pw.rel{{position:relative}}
.pn{{background:var(--rim,#fff);padding:6px;clip-path:{STEP.format(s='6px', s2='12px')}}}
.pi{{background:linear-gradient(180deg,#1d1050,#0d0730 60%,#0a0526);clip-path:{STEP.format(s='6px', s2='12px')};position:relative;overflow:hidden}}
.pi::before{{content:"";position:absolute;left:0;right:0;top:0;height:6px;background:rgba(255,255,255,.12)}}
.ph{{display:flex;justify-content:space-between;align-items:center;padding:14px 22px 12px;font:20px 'P2P',monospace;
  background:linear-gradient(90deg,var(--hc,#FF3B2F),#7a1a9e);color:#fff;text-shadow:3px 3px 0 #000;border-bottom:6px solid #000}}
.pb{{padding:22px 24px}}
.face{{width:96px;height:96px;flex:none;background:var(--fr,#fff);padding:5px;clip-path:{STEP.format(s='4px', s2='8px')}}}
.face img{{display:block;width:100%;height:100%;object-fit:cover;object-position:center 0;clip-path:{STEP.format(s='3px', s2='6px')}}}
.f1{{--fr:#FFD400}}.f2{{--fr:#FF3B2F}}.fc{{--fr:#35D7FF}}.fg{{--fr:#7DFF5A}}
.row{{display:flex;align-items:center;gap:18px}}
.hp{{position:relative;height:40px;background:#000;padding:5px;clip-path:{STEP.format(s='4px', s2='8px')}}}
.hp>i{{position:absolute;inset:5px;background:#3a0710}}
.hp>s{{position:absolute;top:5px;bottom:5px;background:#ff7a1a}}
.hp>u{{position:absolute;top:5px;bottom:5px;background:linear-gradient(#fff6a8 0 22%,#FFD400 22% 62%,#e0a000 62%)}}
.hp>b{{position:absolute;inset:5px;background:repeating-linear-gradient(90deg,transparent 0 22px,rgba(0,0,0,.45) 22px 26px)}}
.hp.l>u,.hp.l>s{{left:5px}}.hp.r>u,.hp.r>s{{right:5px}}
.hp.cy>u{{background:linear-gradient(#d4f7ff 0 22%,#35D7FF 22% 62%,#1a8fb8 62%)}}
.badge{{background:#000;padding:5px;clip-path:{STEP.format(s='4px', s2='8px')}}}
.badge>div{{background:linear-gradient(#4a1a8e,#1d0a50);text-align:center;padding:8px 0 6px;font:46px 'P2P',monospace;color:#FFD400;
  text-shadow:4px 4px 0 #FF3B2F,7px 7px 0 #000;clip-path:{STEP.format(s='3px', s2='6px')}}}
.badge small{{display:block;font-size:14px;color:#fff;text-shadow:2px 2px 0 #000;margin-bottom:6px}}
.vsrow{{display:grid;grid-template-columns:1fr 150px 1fr;gap:12px;align-items:center}}
.nm{{font:22px 'P2P',monospace;line-height:1.55;text-shadow:3px 3px 0 #000}}
.tagp{{font:14px 'P2P',monospace;white-space:nowrap;padding:8px 10px;background:#000;color:#7DFF5A}}
.tagp.r{{color:#FF3B2F}}
.btn{{position:relative;font:24px 'P2P',monospace;text-align:center;padding:24px 8px 20px;color:#fff;text-shadow:3px 3px 0 #000;
  background:linear-gradient(#ff6a5a 0 12%,#FF3B2F 12% 70%,#b8170e 70%);clip-path:{STEP.format(s='5px', s2='10px')}}}
.btn.y{{background:linear-gradient(#fff3a0 0 12%,#FFD400 12% 70%,#c99a00 70%);color:#120a2e;text-shadow:none}}
.btn.k{{background:linear-gradient(#5a3ab0 0 12%,#3a1e8a 12% 70%,#22105e 70%)}}
.nav{{position:absolute;left:0;right:0;bottom:0;height:160px;z-index:30;background:linear-gradient(#1d1050,#07031c);border-top:6px solid #fff;
  box-shadow:0 -6px 0 #2a1a6e;display:grid;grid-template-columns:repeat(5,1fr);padding:0 24px;align-items:center;text-align:center;font:17px 'P2P',monospace;color:#8a7fc6}}
.nav b{{display:block;width:44px;height:44px;margin:0 auto 14px;background:#8a7fc6;clip-path:{STEP.format(s='4px', s2='8px')}}}
.nav .on{{color:#FFD400}}.nav .on b{{background:#FFD400}}
.burst{{position:absolute;z-index:3;border-radius:50%;
  background:repeating-conic-gradient(from 0deg,rgba(255,212,0,.55) 0 7deg,rgba(255,59,47,0) 7deg 15deg);
  -webkit-mask:radial-gradient(closest-side,#000 30%,transparent);mask:radial-gradient(closest-side,#000 30%,transparent)}}
.spark{{position:absolute;z-index:22;width:18px;height:18px;background:#fff;box-shadow:0 0 0 6px #FFD400}}
.out{{text-shadow:6px 6px 0 #FF3B2F,12px 12px 0 #000}}
.pair{{display:grid;grid-template-columns:96px 96px 1fr 200px;gap:14px;align-items:center;padding:14px 0;border-bottom:4px solid rgba(53,215,255,.18)}}
.stamp{{font:20px 'P2P',monospace;text-align:center;padding:12px 6px;line-height:1.4}}
.stamp.ok{{color:#120a2e;background:#7DFF5A;transform:rotate(-4deg);box-shadow:5px 5px 0 #000}}
.stamp.no{{color:#FF3B2F;border:4px solid #FF3B2F}}
.bk{{position:absolute;z-index:10;width:300px;filter:drop-shadow(6px 6px 0 #000)}}
.bk>div{{background:#fff;padding:5px;clip-path:{STEP.format(s='4px', s2='8px')}}}
.bk>div>div{{background:#0d0730;clip-path:{STEP.format(s='3px', s2='6px')}}}
.bk .t{{display:grid;grid-template-columns:44px 1fr 34px;gap:10px;align-items:center;padding:8px 12px;font:17px 'P2P',monospace}}
.bk .t img{{width:44px;height:44px;object-fit:cover;object-position:center 0}}
.bk .t+.t{{border-top:4px solid #2a1a6e}}
.bk .w{{color:#FFD400;background:linear-gradient(90deg,rgba(255,212,0,.18),transparent)}}.bk .l{{color:#6b62a8}}.bk .l img{{filter:grayscale(1) brightness(.6)}}
.bk.boss>div{{background:#FF3B2F}}
.ln{{position:absolute;z-index:5;background:#3a2a8e}}.ln.g{{background:#FFD400}}
"""


def bg(src, dark=.55, pos="50% 50%", tint="rgba(18,10,46,.35)"):
    return (f'<div class="bgs"><img src="{src}" style="object-position:{pos};filter:brightness({1 - dark:.2f}) saturate(1.25)"></div>'
            f'<div class="abs" style="inset:0;z-index:1;background:linear-gradient({tint},rgba(10,4,30,.15) 30%,rgba(10,4,30,.75))"></div>')


def fin(tag):
    return f'<div class="scan"></div><div class="crt"></div><div class="tag">{tag}</div>'


def panel(body, title=None, right="", style="", hc="#FF3B2F", rim="#fff", rel=False, pad=True):
    h = f'<div class="ph" style="--hc:{hc}"><span>{title}</span><span>{right}</span></div>' if title else ""
    b = f'<div class="pb">{body}</div>' if pad else body
    return f'<div class="pw{" rel" if rel else ""}" style="{style}"><div class="pn" style="--rim:{rim}"><div class="pi">{h}{b}</div></div></div>'


def face(name, cls="", size=96, cells=30):
    return f'<div class="face {cls}" style="width:{size}px;height:{size}px"><img src="{P(name, cells, 180)}"></div>'


def hp(pct, side, cy=False, dmg=12):
    s = min(100, pct + dmg)
    return (f'<div class="hp {side}{" cy" if cy else ""}"><i></i><s style="width:calc({s}% - 10px)"></s>'
            f'<u style="width:max(0px,calc({pct}% - 10px))"></u><b></b></div>')


def home():
    top = [("1", "AAMIR", "Aamir Al Saadi", 52, "f1"), ("2", "HASSAN", "Hassan Salhi", 48, ""), ("3", "QUSAI", "Qusai", 40, "f2"),
           ("4", "HAMED", "Hamed Amri", 34, ""), ("5", "OMER", "Omer Al Rusheidi", 30, "")]
    col = {"1": "#FFD400", "2": "#e6ecff", "3": "#ff9a4d"}
    rows = "".join(f'<div class="row" style="padding:5px 0;font:26px \'P2P\',monospace;color:{col.get(r, "#fff")}"><span style="width:56px">{r}</span>'
                   f'{face(f, c, 72)}<span style="flex:1;text-shadow:3px 3px 0 #000">{n}</span><span class="c">{p:05d}</span></div>'
                   for r, n, f, p, c in top)
    hero = (f'<div style="position:relative;height:440px"><img src="{KO3}" style="width:100%;height:100%;object-fit:cover;object-position:28% 60%">'
            '<div class="abs" style="left:0;right:0;bottom:0;padding:30px 26px 24px;background:linear-gradient(transparent,rgba(10,5,38,.96) 45%)">'
            '<div class="p y" style="font-size:22px">&#9654; NEXT FIGHT</div>'
            '<div class="p out" style="font-size:52px;margin-top:14px;color:#fff">ROUND 3</div>'
            '<div class="p c" style="font-size:20px;margin-top:14px">MON 11 JAN · 5:30 PM · THE SOUQ</div></div></div>')
    me = (f'<div class="row">{face("Majdi", "f1", 120, 36)}<div style="flex:1"><div class="p" style="font-size:34px;text-shadow:4px 4px 0 #FF3B2F">MAJDI</div>'
          '<div class="p y" style="font-size:20px;margin-top:12px">10TH · 00024 PTS</div>'
          f'<div style="margin-top:16px">{hp(62, "l")}</div></div></div>'
          '<div class="p" style="font-size:17px;margin-top:20px;color:#9a8fd6;display:flex;justify-content:space-between"><span>NEXT RANK: 22 PTS</span><span class="g">RIVAL: NAWAF</span></div>')
    return f"""
<div class="board" id="sd-home">
  {bg(STAGE, .62, "50% 30%")}
  <div class="logo" style="top:20px"><img src="{LOGO}" style="width:560px"></div>
  {panel(hero, pad=False, rim="#FFD400", style="left:40px;right:40px;top:310px")}
  {panel(me, "YOUR FIGHTER", "1P", style="left:40px;right:40px;top:800px", hc="#c9168a")}
  {panel(rows, "HIGH SCORES", "ROUND 2/10", style="left:40px;right:40px;top:1170px", hc="#1d6fe0")}
  <div class="nav"><div class="on"><b></b>HOME</div><div><b></b>SCORES</div><div><b></b>FIGHTS</div><div><b></b>ROSTER</div><div><b></b>ME</div></div>
  {fin("MOCKUP · PHONE")}
</div>"""


def court(no, stage, a, b, sa, sb, st, hc):
    pa, pb = round(100 * (6 - sb) / 6), round(100 * (6 - sa) / 6)   # your health = games the other side still needs
    t = "tagp" if st == "FIGHT!" else "tagp r"
    body = f"""<div class="vsrow">{hp(pa, "l")}<div class="badge"><div><small>COURT {no}</small>{sa}-{sb}</div></div>{hp(pb, "r", True)}</div>
  <div class="vsrow" style="margin-top:16px"><div class="row" style="gap:10px">{face(a[1][0], "f1", 88)}{face(a[1][1], "f1", 88)}<div class="nm y">{a[0]}</div></div>
    <div style="text-align:center"><span class="{t}">{st}</span></div>
    <div class="row" style="gap:10px;justify-content:flex-end"><div class="nm c" style="text-align:right">{b[0]}</div>{face(b[1][0], "fc", 88)}{face(b[1][1], "fc", 88)}</div></div>"""
    return panel(body, f"STAGE {stage}", "", rel=True, style="margin-bottom:36px", hc=hc)


def wall():
    cs = [court(1, "A", ("MAJDI<br>NAWAF", ["Majdi", "Nawaf Wahaibi"]), ("MUTAZ<br>BASIL", ["Mutaz Zadjali", "Basil"]), 4, 2, "FIGHT!", "#FF3B2F"),
          court(2, "B", ("AAMIR<br>OMER", ["Aamir Al Saadi", "Omer Al Rusheidi"]), ("TALAL<br>JAMAL", ["Talal Hasni", "Jamal Hasni"]), 5, 5, "TIE BREAK", "#c9168a"),
          court(3, "C", ("HASSAN<br>QUSAI", ["Hassan Salhi", "Qusai"]), ("AMJAD<br>A10", ["amjad", "A10"]), 1, 3, "FIGHT!", "#1d6fe0"),
          court(4, "D", ("HAMED<br>SULIEMAN", ["Hamed Amri", "Sulieman"]), ("ANAS<br>HAMZA", ["Anas", "Hamza"]), 0, 0, "FIGHT!", "#14a05a")]
    tick = ('<div class="p" style="font-size:19px;line-height:1.9"><span class="y">K.O.</span> HASSAN &amp; QUSAI 6-1 '
            '&nbsp;<span class="g">PERFECT</span> AAMIR &amp; OMER 6-0</div>')
    clock = ('<div class="p" style="text-align:center;font-size:18px">ROUND 3</div>'
             '<div class="p y" style="text-align:center;font-size:44px;margin-top:12px;text-shadow:4px 4px 0 #FF3B2F">18:42</div>')
    return f"""
<div class="board" id="sd-wall">
  {bg(STAGE, .7, "50% 40%")}
  <div class="logo" style="top:14px;justify-content:flex-start;left:24px"><img src="{LOGO}" style="width:380px"></div>
  <div class="abs" style="right:40px;top:50px;z-index:40;width:300px">{panel(clock, rel=True, rim="#FFD400")}</div>
  <div class="abs" style="left:40px;right:40px;top:230px;z-index:10">{''.join(cs)}</div>
  {panel(tick, style="left:40px;right:40px;top:1575px", rim="#FFD400")}
  <div class="abs" style="left:40px;right:40px;top:1720px;z-index:20;display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:18px">
    <div class="btn">ENTER SCORE</div><div class="btn y">START</div><div class="btn k">TABLES</div></div>
  {fin("MOCKUP · BIG SCREEN")}
</div>"""


def ko():
    sparks = "".join(f'<div class="spark" style="left:{x}px;top:{y}px;transform:scale({s})"></div>'
                     for x, y, s in [(120, 1090, 1), (930, 1060, .8), (180, 1290, .6), (880, 1300, 1.1), (520, 1010, .7)])
    score = '<div class="p y" style="text-align:center;font-size:110px;text-shadow:6px 6px 0 #FF3B2F">6-2</div>'
    return f"""
<div class="board" id="sd-ko">
  <img src="{KO3_P}" class="abs" style="inset:0;width:1080px;height:1920px;object-fit:cover;object-position:40% 0;z-index:0">
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(10,4,30,0) 32%,rgba(40,6,40,.75) 52%,rgba(10,4,30,.96) 70%)"></div>
  <div class="burst" style="left:-260px;top:620px;width:1600px;height:1100px"></div>
  <div class="abs" style="left:40px;right:40px;top:50px;z-index:20;display:grid;grid-template-columns:1fr 150px 1fr;gap:12px;align-items:center">
    {hp(78, "l")}<div class="badge"><div style="font-size:40px">K.O.</div></div>{hp(0, "r", True, 0)}</div>
  <div class="abs" style="left:40px;right:40px;top:130px;z-index:20;display:flex;justify-content:space-between">
    <span class="p y" style="font-size:24px;text-shadow:3px 3px 0 #000">1P MAJDI</span><span class="p r" style="font-size:24px;text-shadow:3px 3px 0 #000">2P MUTAZ</span></div>
  {sparks}
  <div class="title p" style="top:1100px;font-size:200px;text-shadow:8px 8px 0 #FF3B2F,16px 16px 0 #000">K.O.!</div>
  <div class="p" style="position:absolute;top:1380px;left:0;right:0;text-align:center;font-size:54px;z-index:20;text-shadow:5px 5px 0 #FF3B2F,9px 9px 0 #000">MAJDI &amp; NAWAF</div>
  <div class="p" style="position:absolute;top:1475px;left:0;right:0;text-align:center;font-size:26px;z-index:20;text-shadow:3px 3px 0 #000">BEAT MUTAZ &amp; BASIL · COURT 1</div>
  <div class="abs" style="left:330px;right:330px;top:1545px;z-index:20">{panel(score, rel=True, rim="#FFD400")}</div>
  <div class="p g" style="position:absolute;top:1780px;left:0;right:0;text-align:center;font-size:26px;z-index:20;text-shadow:3px 3px 0 #000">&#9650; TOP OF STAGE A</div>
  {fin("MOCKUP · RESULT TAKEOVER")}
</div>"""


def start():
    pairs = [("Majdi", "Nawaf Wahaibi", "MAJDI<br>NAWAF", True), ("Aamir Al Saadi", "Omer Al Rusheidi", "AAMIR<br>OMER", True),
             ("Hassan Salhi", "Qusai", "HASSAN<br>QUSAI", False), ("Talal Hasni", "Jamal Hasni", "TALAL<br>JAMAL", True),
             ("Hamed Amri", "Sulieman", "HAMED<br>SULIEMAN", False), ("Anas", "Hamza", "ANAS<br>HAMZA", False)]
    rows = "".join(f'<div class="pair">{face(a, "fg" if r else "", 96)}{face(b, "fg" if r else "", 96)}'
                   f'<span class="p" style="font-size:22px;line-height:1.55;text-shadow:3px 3px 0 #000">{n}</span>'
                   f'<span class="stamp {"ok" if r else "no"}">{"READY<br>+2" if r else "PRESS<br>START"}</span></div>' for a, b, n, r in pairs)
    clock = ('<div class="p y" style="text-align:center;font-size:110px;text-shadow:6px 6px 0 #FF3B2F,10px 10px 0 #000">17:12</div>'
             '<div class="p" style="text-align:center;font-size:20px;margin-top:18px">LEFT TO EARN THE +2</div>'
             f'<div style="margin-top:20px">{hp(70, "l", True, 0)}</div>')
    return f"""
<div class="board" id="sd-start">
  {bg(STAGE, .66, "30% 50%")}
  <div class="logo" style="top:24px"><img src="{LOGO}" style="width:500px"></div>
  <div class="title p" style="top:300px;font-size:72px;text-shadow:6px 6px 0 #FF3B2F,12px 12px 0 #000">PRESS START</div>
  <div class="p c" style="position:absolute;top:410px;left:0;right:0;text-align:center;font-size:24px;z-index:20;text-shadow:3px 3px 0 #000">CHECK IN BY 6:00 PM · +2 PTS EACH</div>
  {panel(clock, style="left:150px;right:150px;top:480px", rim="#FFD400")}
  {panel(rows, "6 OF 16 TEAMS READY", "INSERT COIN", style="left:40px;right:40px;top:860px", hc="#14a05a")}
  <div class="p r" style="position:absolute;top:1790px;left:0;right:0;text-align:center;font-size:24px;z-index:20;text-shadow:3px 3px 0 #000">TAP YOUR FACE · BOTH PLAYERS</div>
  {fin("MOCKUP · KIOSK CHECK-IN")}
</div>"""


def bracket():
    def t(name, face_, sc, cls):
        return f'<div class="t {cls}"><img src="{P(face_, 20, 88)}"><span>{name}</span><span style="text-align:right">{sc}</span></div>'

    def bk(x, y, a, b, won=1, boss=False):
        ca, cb = ("w", "l") if won == 1 else (("l", "w") if won == 2 else ("", ""))
        return (f'<div class="bk{" boss" if boss else ""}" style="left:{x}px;top:{y}px"><div><div>'
                f'{t(a[0], a[1], a[2], ca)}{t(b[0], b[1], b[2], cb)}</div></div></div>')
    qx, sx, fx = 40, 390, 740
    # each box is ~132px tall; rows centre at +38 (top team) and +98 (bottom team)
    q = [bk(qx, 420, ("MAJDI", "Majdi", 6), ("TALAL", "Talal Hasni", 4)), bk(qx, 660, ("AAMIR", "Aamir Al Saadi", 6), ("ANAS", "Anas", 2)),
         bk(qx, 1020, ("HASSAN", "Hassan Salhi", 3), ("HAMED", "Hamed Amri", 6), 2), bk(qx, 1260, ("AMJAD", "amjad", 6), ("MUTAZ", "Mutaz Zadjali", 5))]
    s = [bk(sx, 540, ("MAJDI", "Majdi", 4), ("AAMIR", "Aamir Al Saadi", 6), 2), bk(sx, 1140, ("HAMED", "Hamed Amri", 6), ("AMJAD", "amjad", 3))]
    f = [bk(fx, 840, ("AAMIR", "Aamir Al Saadi", ""), ("HAMED", "Hamed Amri", ""), 0, boss=True)]
    L = [  # x, y, w, h, gold (winner's path)
        (340, 455, 26, 6, 1), (366, 455, 6, 125, 1), (366, 578, 24, 6, 1),        # QF1 top -> SF1 top
        (340, 695, 26, 6, 1), (366, 640, 6, 61, 1), (366, 638, 24, 6, 1),         # QF2 top -> SF1 bottom
        (340, 1115, 26, 6, 1), (366, 1115, 6, 63, 1), (366, 1176, 24, 6, 1),      # QF3 bottom -> SF2 top
        (340, 1295, 26, 6, 1), (366, 1238, 6, 63, 1), (366, 1236, 24, 6, 1),      # QF4 top -> SF2 bottom
        (690, 636, 26, 6, 1), (716, 636, 6, 242, 1), (716, 876, 24, 6, 1),        # SF1 bottom -> final top
        (690, 1176, 26, 6, 1), (716, 938, 6, 244, 1), (716, 936, 24, 6, 1)]      # SF2 top -> final bottom
    lines = "".join(f'<div class="ln{" g" if g else ""}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>' for x, y, w, h, g in L)
    prize = ('<div class="p y" style="text-align:center;font-size:28px;text-shadow:3px 3px 0 #000">WINNERS: 14 OMR VOUCHER EACH</div>'
             '<div class="p" style="text-align:center;font-size:18px;margin-top:16px;color:#c9c2f0">GRAND CHAMPION CROWNED ON NIGHT 10</div>')
    return f"""
<div class="board" id="sd-bracket">
  {bg(KO_STAGE, .72, "60% 50%")}
  <div class="logo" style="top:16px"><img src="{LOGO}" style="width:420px"></div>
  <div class="title p" style="top:250px;font-size:56px;text-shadow:5px 5px 0 #FF3B2F,10px 10px 0 #000">TOURNAMENT</div>
  <div class="p y" style="position:absolute;top:360px;left:40px;font-size:20px;z-index:20;text-shadow:3px 3px 0 #000">QUARTER</div>
  <div class="p y" style="position:absolute;top:360px;left:390px;font-size:20px;z-index:20;text-shadow:3px 3px 0 #000">SEMI</div>
  <div class="p r" style="position:absolute;top:360px;left:740px;font-size:20px;z-index:20;text-shadow:3px 3px 0 #000">FINAL BOSS</div>
  {lines}{''.join(q + s + f)}
  <div class="p" style="position:absolute;top:1010px;left:740px;width:300px;text-align:center;font-size:24px;line-height:1.6;z-index:20;color:#FFD400;text-shadow:3px 3px 0 #FF3B2F,6px 6px 0 #000">FIRST TO 9<br><span class="c" style="font-size:18px;text-shadow:3px 3px 0 #000">COURT 1</span></div>
  {panel(prize, style="left:40px;right:40px;top:1580px", rim="#FFD400")}
  {fin("MOCKUP · BRACKET")}
</div>"""


def new():
    bolts = "".join(f'<div class="abs" style="left:{x}px;top:0;width:60px;height:1920px;z-index:2;background:rgba(255,212,0,.10);transform:skewX(-18deg)"></div>'
                    for x in (60, 300, 760, 980))
    pic = f'<img src="{px("Mustafa Bassam", 60, 720)}" style="display:block;width:100%;height:860px;object-fit:cover;object-position:center 0">'
    when = ('<div class="p c" style="text-align:center;font-size:24px">FIRST FIGHT · STAGE C</div>'
            '<div class="p y" style="text-align:center;font-size:24px;margin-top:16px">TONIGHT 5:30 PM</div>')
    return f"""
<div class="board" id="sd-new">
  {bg(STAGE, .55, "70% 50%", "rgba(120,10,40,.45)")}
  {bolts}
  <div class="abs" style="left:-40px;right:-40px;top:150px;height:250px;z-index:5;background:linear-gradient(#ff5a4a,#FF3B2F 50%,#b8170e);border-top:10px solid #FFD400;border-bottom:10px solid #FFD400;transform:rotate(-3deg);box-shadow:0 14px 0 #000"></div>
  <div class="title p" style="top:190px;font-size:50px;color:#fff;text-shadow:5px 5px 0 #000;transform:rotate(-3deg)">HERE COMES A</div>
  <div class="title p" style="top:282px;font-size:60px;text-shadow:5px 5px 0 #000,9px 9px 0 #7a1a9e;transform:rotate(-3deg)">NEW CHALLENGER!</div>
  <div class="burst" style="left:-160px;top:420px;width:1400px;height:1100px;opacity:.7"></div>
  {panel(pic, pad=False, rim="#FFD400", style="left:180px;right:180px;top:480px")}
  <div class="title p" style="top:1420px;font-size:84px;color:#fff;text-shadow:6px 6px 0 #FF3B2F,12px 12px 0 #000">MUSTAFA</div>
  <div class="abs" style="left:150px;right:150px;top:1560px;z-index:20">{panel(when, rel=True)}</div>
  {fin("MOCKUP · FIRST-TIMER")}
</div>"""


if __name__ == "__main__":
    html = ("<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + EXTRA + "</style></head><body>"
            + home() + wall() + ko() + start() + bracket() + new() + "</body></html>")
    open(os.path.join(SP, "showdown", "showdown-mock.html"), "w").write(html)
    print("wrote")
