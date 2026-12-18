# -*- coding: utf-8 -*-
"""OPEN ROAD (working name) — a road-trip RACING FESTIVAL season across Oman,
mocked up for the owner (18 Dec 2026: "Forza Horizon is coming up, can we do a
theme around that" -> "mock up, let's see"). The GENRE and the mood — open
roads, sunset, festival, race board — and nothing of that game's own: no name,
no logo, no "Horizon", no festival branding, no class letters.

Six 1080x1920 boards: phone home, the big-screen RACE BOARD, the finish-line
takeover, PIT STOP check-in (+2 by 6 PM), the season TOUR map, the driver card.
The landscapes are drawn here in SVG (Hajar mountains, dunes, a road to the
sun); faces are the players' Heist portraits. Figures are ILLUSTRATIVE.

  python3.13 ops/mock-openroad.py && \
  OUT=brand/themes-vol11/openroad IDS=or-home,or-board,or-finish,or-pit,or-tour,or-card node ops/render-mock-showdown.mjs
"""
import base64
import io
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
R = {n: p for p, n in json.load(open(os.path.join(SP, "showdown", "roster.json")))}
NAME = "OPEN ROAD"


def photo(name, w=360):
    im = Image.open(os.path.join(SP, "portraits", R[name] + ".jpg")).convert("RGB")
    im = im.crop((0, 0, im.width, int(im.height * .80)))           # drop the painted name banner
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


SKIES = {
    "sunset": ("#1b0b3f", "#5d1b7c", "#d63c8a", "#ff8a3d", "#ffd166", "#6b2a7a", "#3b1452", "#c4542f", "#7e2a22"),
    "dusk":   ("#07122e", "#1d2a6b", "#6a3aa0", "#e0558e", "#ffb36b", "#2f2f7a", "#1a1748", "#9a3f5a", "#5a1f3c"),
    "dawn":   ("#14304f", "#2d6a8f", "#f08a8a", "#ffc38a", "#fff0b5", "#4a6a8f", "#2a4060", "#d9925a", "#a2563a"),
}


def scene(kind="sunset", h=1920, road=True, sun_y=.36):
    s0, s1, s2, s3, s4, m1, m2, d1, d2 = SKIES[kind]
    H = h; hz = int(H * (sun_y + .13))
    sy = int(H * sun_y)
    far = " ".join(f"{x},{hz - (60 + (x * 37 % 90)) if x % 120 else hz - 150}" for x in range(0, 1081, 60))
    near = " ".join(f"{x},{hz + 20 - (30 + (x * 53 % 110))}" for x in range(0, 1081, 45))
    dash = ""
    if road:
        y, ln = hz + 30, 14
        while y < H:
            k = (y - hz) / (H - hz)
            w = 6 + 26 * k
            dash += f'<polygon points="{540 - w / 2},{y} {540 + w / 2},{y} {540 + w / 2 * 1.15},{y + ln} {540 - w / 2 * 1.15},{y + ln}" fill="#ffd166"/>'
            y += ln * 2.2; ln = 14 + 90 * k
    roadp = (f'<polygon points="500,{hz} 580,{hz} 1180,{H} -100,{H}" fill="#1d1426"/>'
             f'<polyline points="500,{hz} -100,{H}" stroke="#fff" stroke-width="6" fill="none" opacity=".7"/>'
             f'<polyline points="580,{hz} 1180,{H}" stroke="#fff" stroke-width="6" fill="none" opacity=".7"/>{dash}') if road else ""
    return f"""<svg class="scene" viewBox="0 0 1080 {H}" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="sky{kind}" x2="0" y2="1"><stop offset="0" stop-color="{s0}"/><stop offset=".3" stop-color="{s1}"/>
<stop offset=".55" stop-color="{s2}"/><stop offset=".75" stop-color="{s3}"/><stop offset="1" stop-color="{s4}"/></linearGradient>
<radialGradient id="sun{kind}"><stop offset="0" stop-color="#fff6c8"/><stop offset=".55" stop-color="#ffd166"/><stop offset="1" stop-color="#ff8a3d"/></radialGradient>
<linearGradient id="dune{kind}" x2="0" y2="1"><stop offset="0" stop-color="{d1}"/><stop offset="1" stop-color="{d2}"/></linearGradient></defs>
<rect width="1080" height="{hz + 2}" fill="url(#sky{kind})"/>
<circle cx="540" cy="{sy}" r="{int(H * .15)}" fill="url(#sun{kind})" opacity=".95"/>
<circle cx="540" cy="{sy}" r="{int(H * .22)}" fill="#ffd166" opacity=".10"/>
<polygon points="0,{hz} {far} 1080,{hz}" fill="{m1}"/>
<polygon points="0,{hz + 30} {near} 1080,{hz + 30}" fill="{m2}"/>
<path d="M0 {hz + 20} C 260 {hz - 30}, 420 {hz + 60}, 640 {hz + 10} S 980 {hz - 20}, 1080 {hz + 30} L1080 {H} L0 {H}Z" fill="url(#dune{kind})"/>
{roadp}</svg>"""


CAR = ('<svg class="car" viewBox="0 0 120 44" xmlns="http://www.w3.org/2000/svg"><path d="M4 30 L10 20 L34 16 L52 6 L84 6 L100 18 L114 22 L116 32 L4 32Z" fill="var(--c)"/>'
       '<path d="M56 10 L82 10 L94 18 L50 18Z" fill="#0d1726" opacity=".85"/><rect x="4" y="27" width="112" height="4" fill="#0d1726" opacity=".35"/>'
       '<circle cx="28" cy="33" r="9" fill="#0d1726"/><circle cx="28" cy="33" r="4" fill="#cfd8e6"/>'
       '<circle cx="92" cy="33" r="9" fill="#0d1726"/><circle cx="92" cy="33" r="4" fill="#cfd8e6"/></svg>')

CSS = bundle() + """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#000}
.board{position:relative;width:1080px;height:1920px;overflow:hidden;color:#fff;font-family:'JetBrains Mono',monospace;background:#0d1020}
.scene{position:absolute;inset:0;width:100%;height:100%;z-index:0}
.abs{position:absolute}
.tag{position:absolute;right:26px;top:22px;z-index:90;font:600 15px 'JetBrains Mono',monospace;color:rgba(255,255,255,.55);letter-spacing:.08em}
.D{font-family:'Archivo',sans-serif;font-style:italic;font-weight:900;font-variation-settings:'wdth' 125,'wght' 900;text-transform:uppercase;line-height:.92;letter-spacing:-.01em}
.M{font-family:'JetBrains Mono',monospace;font-weight:700;letter-spacing:.12em;text-transform:uppercase}
.pk{color:#FF3D7F}.tl{color:#19E3C9}.yl{color:#FFC93C}.gr{color:#5BFF9A}.rd{color:#FF5A4A}
.logo{position:absolute;z-index:40;display:flex;align-items:flex-end;gap:16px}
.logo .w{font-size:86px;text-shadow:0 6px 0 rgba(0,0,0,.35)}
.logo .w span{color:#FFC93C}
.stripe{height:12px;background:linear-gradient(90deg,#FF3D7F 0 33%,#FFC93C 33% 66%,#19E3C9 66%);transform:skewX(-20deg)}
.glass{position:absolute;z-index:10;background:rgba(10,14,32,.78);border:2px solid rgba(255,255,255,.14);border-radius:22px;backdrop-filter:blur(6px);box-shadow:0 20px 40px rgba(0,0,0,.35)}
.glass.rel{position:relative}
.lbl{font:700 18px 'JetBrains Mono',monospace;letter-spacing:.16em;text-transform:uppercase;color:#19E3C9}
.chip{display:inline-block;transform:skewX(-14deg);padding:10px 18px;font:700 18px 'JetBrains Mono',monospace;letter-spacing:.12em;text-transform:uppercase;background:#FF3D7F;color:#fff}
.chip>b{display:inline-block;transform:skewX(14deg);font-weight:700}
.chip.y{background:#FFC93C;color:#1a1030}.chip.t{background:#19E3C9;color:#06202a}.chip.k{background:rgba(255,255,255,.12)}
.ph{border-radius:16px;overflow:hidden;background:#222;flex:none}
.ph img{display:block;width:100%;height:100%;object-fit:cover;object-position:center 8%}
.plate{display:inline-flex;align-items:center;gap:12px;background:#f4f1e8;color:#121212;border:4px solid #121212;border-radius:10px;padding:6px 14px;font:700 24px 'JetBrains Mono',monospace;letter-spacing:.1em;box-shadow:0 4px 0 rgba(0,0,0,.4)}
.plate i{font-style:normal;background:#FF3D7F;color:#fff;padding:2px 8px;border-radius:4px;font-size:18px}
.row{display:flex;align-items:center;gap:18px}
.pos{width:92px;font-size:52px}
.up{color:#5BFF9A;font:700 20px 'JetBrains Mono',monospace}.dn{color:#FF5A4A;font:700 20px 'JetBrains Mono',monospace}
.nav{position:absolute;left:0;right:0;bottom:0;height:150px;z-index:30;background:rgba(8,10,24,.94);border-top:2px solid rgba(255,255,255,.12);display:grid;grid-template-columns:repeat(5,1fr);padding:0 24px;align-items:center;text-align:center;font:700 16px 'JetBrains Mono',monospace;letter-spacing:.1em;color:#8b8fb0}
.nav b{display:block;width:42px;height:42px;margin:0 auto 12px;border-radius:12px;background:#2a2f52}
.nav .on{color:#FFC93C}.nav .on b{background:linear-gradient(135deg,#FF3D7F,#FFC93C)}
.lane{position:relative;height:66px;border-radius:12px;background:#1b1426;overflow:hidden}
.lane::before{content:"";position:absolute;left:0;right:0;top:31px;height:4px;background:repeating-linear-gradient(90deg,#ffd166 0 36px,transparent 36px 70px);opacity:.75}
.lane .fin{position:absolute;right:0;top:0;bottom:0;width:36px;background:conic-gradient(#fff 25%,#111 0 50%,#fff 0 75%,#111 0) 0 0/18px 18px}
.lane .car{position:absolute;top:10px;width:120px;height:44px;filter:drop-shadow(0 6px 0 rgba(0,0,0,.35))}
.lane .trail{position:absolute;left:0;top:26px;height:14px;border-radius:7px;opacity:.55}
.gm{font-size:56px;width:70px;text-align:right}
.check{position:absolute;left:0;right:0;height:120px;background:conic-gradient(#fff 25%,#111 0 50%,#fff 0 75%,#111 0) 0 0/60px 60px}
.bar{height:20px;border-radius:10px;background:rgba(255,255,255,.12);overflow:hidden}
.bar u{display:block;height:100%;border-radius:10px}
.pin{position:absolute;z-index:20;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;border:6px solid #fff;display:flex;align-items:center;justify-content:center;font:700 22px 'JetBrains Mono',monospace}
"""


def logo(top, left=None, size=86):
    pos = f"top:{top}px;" + (f"left:{left}px" if left is not None else "left:0;right:0;justify-content:center")
    return (f'<div class="logo" style="{pos}"><div><div class="D w" style="font-size:{size}px">OPEN <span>ROAD</span></div>'
            f'<div class="stripe" style="margin-top:12px"></div><div class="M" style="font-size:16px;margin-top:12px;color:#ffe6c8">VOL.11 · PADEL FESTIVAL · OMAN</div></div></div>')


def chip(t, c=""):
    return f'<span class="chip {c}"><b>{t}</b></span>'


def home():
    rows = [("P1", "AAMIR & OMER", ["Aamir Al Saadi", "Omer Al Rusheidi"], 52, "▲1"), ("P2", "HASSAN & QUSAI", ["Hassan Salhi", "Qusai"], 48, "▼1"),
            ("P3", "HAMED & SULIEMAN", ["Hamed Amri", "Sulieman"], 40, "▲3"), ("P4", "MAJDI & NAWAF", ["Majdi", "Nawaf Wahaibi"], 34, "—")]
    lb = "".join(f'<div class="row" style="padding:12px 0;border-bottom:2px solid rgba(255,255,255,.08)"><div class="D pos {"yl" if p == "P1" else ""}">{p}</div>'
                 f'<div class="ph" style="width:64px;height:64px"><img src="{photo(f[0], 140)}"></div><div class="ph" style="width:64px;height:64px;margin-left:-26px;border:3px solid #0a0e20"><img src="{photo(f[1], 140)}"></div>'
                 f'<div class="M" style="flex:1;font-size:21px">{n}</div><div class="{"up" if "▲" in m else "dn" if "▼" in m else "M"}" style="width:60px">{m}</div>'
                 f'<div class="D yl" style="font-size:40px;width:90px;text-align:right">{pt}</div></div>' for p, n, f, pt, m in rows)
    return f"""
<div class="board" id="or-home">
  <div class="abs" style="left:0;right:0;top:0;height:900px">{scene("sunset", 900)}</div>
  <div class="abs" style="left:0;right:0;top:620px;height:300px;z-index:1;background:linear-gradient(transparent,#0d1020)"></div>
  {logo(60, 50, 78)}
  <div class="abs" style="left:50px;right:50px;top:470px;z-index:20">
    {chip("Next stop · 3 of 10", "y")}
    <div class="D" style="font-size:96px;margin-top:22px;text-shadow:0 6px 0 rgba(0,0,0,.35)">WAHIBA<br>SANDS</div>
    <div class="M" style="font-size:22px;margin-top:20px;color:#ffe6c8">MON 11 JAN · 5:30 PM · 9 GRID SLOTS LEFT</div></div>
  <div class="glass" style="left:40px;right:40px;top:900px;padding:26px 30px">
    <div class="row" style="justify-content:space-between"><div class="lbl">Your season</div>{chip("Pit stop by 6 PM +2", "t")}</div>
    <div class="row" style="margin-top:22px"><div class="ph" style="width:130px;height:150px"><img src="{photo("Majdi", 260)}"></div>
      <div style="flex:1"><div class="D" style="font-size:54px">MAJDI</div><div style="margin-top:14px"><span class="plate"><i>OM</i>MAJ · 10</span></div>
        <div class="M" style="font-size:18px;margin-top:16px;color:#c9cbe6">P10 · 24 PTS · SKILL CHAIN x2</div></div></div></div>
  <div class="glass" style="left:40px;right:40px;top:1200px;padding:24px 30px 14px">
    <div class="row" style="justify-content:space-between"><div class="lbl">Festival standings</div><div class="M" style="font-size:16px;color:#8b8fb0">AFTER STOP 2</div></div>{lb}</div>
  <div class="nav"><div class="on"><b></b>HOME</div><div><b></b>STANDINGS</div><div><b></b>RACES</div><div><b></b>GARAGE</div><div><b></b>ME</div></div>
  <div class="tag">MOCKUP · PHONE</div>
</div>"""


def lane(team, faces, games, col):
    x = round(games / 6 * 100)
    return (f'<div class="row" style="gap:14px;margin-top:14px"><div class="ph" style="width:66px;height:66px"><img src="{photo(faces[0], 140)}"></div>'
            f'<div class="ph" style="width:66px;height:66px;margin-left:-30px;border:3px solid #0a0e20"><img src="{photo(faces[1], 140)}"></div>'
            f'<div style="flex:1"><div class="M" style="font-size:17px;margin-bottom:8px">{team}</div><div class="lane">'
            f'<div class="trail" style="width:calc({x}% - 60px);background:{col}"></div>'
            f'<div class="car" style="--c:{col};left:calc({x}% * .82)">{CAR}</div><div class="fin"></div></div></div>'
            f'<div class="D gm" style="color:{col}">{games}</div></div>')


def heat(no, heat_, a, b, ga, gb, note):
    return (f'<div class="glass rel" style="padding:20px 26px 22px;margin-bottom:20px">'
            f'<div class="row" style="justify-content:space-between"><div class="row" style="gap:12px">{chip(f"Court {no}", "y")}<div class="lbl">Heat {heat_}</div></div>'
            f'<div class="M" style="font-size:16px;color:{"#FF3D7F" if "TIE" in note else "#5BFF9A"}">{note}</div></div>'
            f'{lane(a[0], a[1], ga, "#FF3D7F")}{lane(b[0], b[1], gb, "#19E3C9")}</div>')


def board():
    hs = [heat(1, "A", ("MAJDI & NAWAF", ["Majdi", "Nawaf Wahaibi"]), ("MUTAZ & BASIL", ["Mutaz Zadjali", "Basil"]), 4, 2, "● LIVE"),
          heat(2, "B", ("AAMIR & OMER", ["Aamir Al Saadi", "Omer Al Rusheidi"]), ("TALAL & JAMAL", ["Talal Hasni", "Jamal Hasni"]), 5, 5, "TIE-BREAK"),
          heat(3, "C", ("HASSAN & QUSAI", ["Hassan Salhi", "Qusai"]), ("AMJAD & A10", ["amjad", "A10"]), 1, 3, "● LIVE"),
          heat(4, "D", ("HAMED & SULIEMAN", ["Hamed Amri", "Sulieman"]), ("ANAS & HAMZA", ["Anas", "Hamza"]), 0, 0, "LIGHTS OUT")]
    return f"""
<div class="board" id="or-board">
  {scene("dusk", 1920, True, .2)}
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(8,10,30,.15),rgba(8,10,30,.55) 30%,rgba(8,10,30,.8))"></div>
  {logo(46, 44, 64)}
  <div class="glass" style="right:40px;top:50px;padding:18px 26px;text-align:right"><div class="M" style="font-size:16px;color:#ffe6c8">STOP 3 · WAHIBA SANDS</div>
    <div class="D yl" style="font-size:60px;margin-top:8px">18:42</div></div>
  <div class="abs" style="left:40px;right:40px;top:300px;z-index:10">{''.join(hs)}</div>
  <div class="glass" style="left:40px;right:40px;top:1590px;padding:18px 26px"><div class="M" style="font-size:18px;line-height:1.8">
    <span class="yl">FINISH</span> HASSAN &amp; QUSAI 6-1 &nbsp; <span class="gr">▲3</span> HAMED &amp; SULIEMAN TO P3 &nbsp; <span class="pk">SKILL CHAIN x3</span> AAMIR</div></div>
  <div class="abs" style="left:40px;right:40px;top:1740px;z-index:20;display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:18px">
    {chip("Enter result")} {chip("Pit stop", "t")} {chip("Standings", "k")}</div>
  <div class="tag">MOCKUP · BIG SCREEN</div>
</div>"""


def finish():
    return f"""
<div class="board" id="or-finish">
  {scene("sunset", 1920, True, .3)}
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(8,10,30,.1),rgba(8,10,30,.2) 40%,rgba(8,10,30,.9) 75%)"></div>
  <div class="check" style="top:0;z-index:5;transform:skewY(-4deg);transform-origin:0 0;top:-40px"></div>
  <div class="abs" style="left:50px;top:170px;z-index:20">{chip("Court 1 · Heat A", "y")}</div>
  <div class="D" style="position:absolute;left:44px;top:250px;z-index:20;font-size:190px;color:#FFC93C;text-shadow:0 10px 0 #FF3D7F,0 20px 0 rgba(0,0,0,.4)">FINISH!</div>
  <div class="abs" style="left:60px;right:60px;top:560px;z-index:15;display:flex;gap:30px;justify-content:center">
    <div class="ph" style="width:440px;height:560px;transform:rotate(-4deg);border:8px solid #fff;box-shadow:0 20px 0 rgba(0,0,0,.35)"><img src="{photo("Majdi", 600)}"></div>
    <div class="ph" style="width:440px;height:560px;transform:rotate(4deg) translateY(40px);border:8px solid #fff;box-shadow:0 20px 0 rgba(0,0,0,.35)"><img src="{photo("Nawaf Wahaibi", 600)}"></div></div>
  <div class="D" style="position:absolute;left:0;right:0;top:1250px;text-align:center;z-index:20;font-size:80px">MAJDI &amp; NAWAF</div>
  <div class="M" style="position:absolute;left:0;right:0;top:1355px;text-align:center;z-index:20;font-size:24px;color:#ffe6c8">FIRST ACROSS THE LINE · BEAT MUTAZ &amp; BASIL</div>
  <div class="D yl" style="position:absolute;left:0;right:0;top:1420px;text-align:center;z-index:20;font-size:200px;text-shadow:0 10px 0 #FF3D7F">6-2</div>
  <div class="abs" style="left:0;right:0;top:1680px;z-index:20;display:flex;gap:18px;justify-content:center">{chip("+3 pts")} {chip("Skill chain x3", "y")} {chip("▲ P1 Heat A", "t")}</div>
  <div class="tag">MOCKUP · RESULT TAKEOVER</div>
</div>"""


def pit():
    g = [("MAJDI & NAWAF", ["Majdi", "Nawaf Wahaibi"], "IN +2", "t"), ("AAMIR & OMER", ["Aamir Al Saadi", "Omer Al Rusheidi"], "IN +2", "t"),
         ("HASSAN & QUSAI", ["Hassan Salhi", "Qusai"], "ON THE WAY", "k"), ("TALAL & JAMAL", ["Talal Hasni", "Jamal Hasni"], "IN +2", "t"),
         ("HAMED & SULIEMAN", ["Hamed Amri", "Sulieman"], "ON THE WAY", "k"), ("ANAS & HAMZA", ["Anas", "Hamza"], "ON THE WAY", "k")]
    rows = "".join(f'<div class="row" style="padding:14px 0;border-bottom:2px solid rgba(255,255,255,.08)"><div class="D" style="width:70px;font-size:40px;color:#8b8fb0">{i + 1:02d}</div>'
                   f'<div class="ph" style="width:76px;height:76px"><img src="{photo(f[0], 160)}"></div><div class="ph" style="width:76px;height:76px;margin-left:-30px;border:3px solid #0a0e20"><img src="{photo(f[1], 160)}"></div>'
                   f'<div class="M" style="flex:1;font-size:21px">{n}</div>{chip(s, c)}</div>' for i, (n, f, s, c) in enumerate(g))
    return f"""
<div class="board" id="or-pit">
  <div class="abs" style="left:0;right:0;top:0;height:760px">{scene("dusk", 760, True, .3)}</div>
  <div class="abs" style="left:0;right:0;top:520px;height:260px;z-index:1;background:linear-gradient(transparent,#0d1020)"></div>
  {logo(50, 50, 60)}
  <div class="D" style="position:absolute;left:50px;top:300px;z-index:20;font-size:150px;text-shadow:0 8px 0 rgba(0,0,0,.4)">PIT<br><span class="yl">STOP</span></div>
  <div class="glass" style="left:40px;right:40px;top:700px;padding:26px 30px">
    <div class="row" style="justify-content:space-between;align-items:flex-end">
      <div><div class="lbl">Check in by 6:00 PM</div><div class="D" style="font-size:110px;margin-top:10px">17:12</div></div>
      <div style="text-align:right"><div class="D gr" style="font-size:80px">+2</div><div class="M" style="font-size:16px;color:#c9cbe6">PTS EACH</div></div></div>
    <div class="bar" style="margin-top:22px"><u style="width:62%;background:linear-gradient(90deg,#19E3C9,#5BFF9A)"></u></div></div>
  <div class="glass" style="left:40px;right:40px;top:1060px;padding:22px 30px 10px">
    <div class="row" style="justify-content:space-between"><div class="lbl">The grid</div><div class="M" style="font-size:16px;color:#5BFF9A">6 OF 16 IN</div></div>{rows}</div>
  <div class="M" style="position:absolute;left:0;right:0;top:1790px;text-align:center;font-size:20px;color:#ffe6c8;z-index:20">TAP YOUR FACE · BOTH DRIVERS</div>
  <div class="tag">MOCKUP · KIOSK CHECK-IN</div>
</div>"""


def tour():
    stops = [("MUSCAT CORNICHE", "4 JAN", 1), ("NIZWA", "6 JAN", 1), ("WAHIBA SANDS", "11 JAN", 2), ("JEBEL AKHDAR", "13 JAN", 0), ("SUR", "18 JAN", 0),
             ("RAS AL JINZ", "20 JAN", 0), ("SALALAH", "25 JAN", 0), ("MUSANDAM", "27 JAN", 0), ("THE CLUB · 2X", "1 FEB", 0), ("SHOWCASE · 2X", "3 FEB", 0)]
    pts = [(150 + (90 if i % 2 else 0), 440 + i * 132) for i in range(10)]
    d = f"M{pts[0][0]},{pts[0][1]} " + " ".join(f"C{pts[i-1][0]},{(pts[i-1][1]+pts[i][1])//2} {pts[i][0]},{(pts[i-1][1]+pts[i][1])//2} {pts[i][0]},{pts[i][1]}" for i in range(1, len(pts)))
    done_len = 290
    path = (f'<svg class="abs" style="inset:0;z-index:5" viewBox="0 0 1080 1920"><path d="{d}" fill="none" stroke="#1d1426" stroke-width="44" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#ffd166" stroke-width="5" stroke-dasharray="26 22" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#FF3D7F" stroke-width="12" stroke-dasharray="{done_len} 9999"/></svg>')
    pins = ""
    for i, ((n, dt, st), (x, y)) in enumerate(zip(stops, pts)):
        bg = "#FF3D7F" if st == 1 else ("#FFC93C" if st == 2 else "#2a2f52")
        col = "#1a1030" if st == 2 else "#fff"
        mark = "✓" if st == 1 else i + 1
        right = True
        lx = 360
        al = "left" if right else "right"
        pos = f"left:{lx}px" if right else f"right:{1080 - lx}px"
        size = "96px" if st == 2 else "64px"
        pins += (f'<div class="pin" style="left:{x}px;top:{y}px;background:{bg};color:{col};width:{size};height:{size};margin:-{int(size[:-2]) // 2}px 0 0 -{int(size[:-2]) // 2}px">{mark}</div>'
                 f'<div class="abs" style="{pos};top:{y - 34}px;z-index:21;text-align:{al}"><div class="D" style="font-size:{40 if st == 2 else 32}px;{"color:#FFC93C" if st == 2 else ""}">{n}</div>'
                 f'<div class="M" style="font-size:16px;margin-top:6px;color:{"#FFC93C" if st == 2 else "#c9cbe6"}">{dt}{" · NEXT" if st == 2 else (" · DONE" if st == 1 else "")}</div></div>')
    return f"""
<div class="board" id="or-tour">
  {scene("dawn", 1920, False, .12)}
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(8,10,30,.1),rgba(8,10,30,.7) 22%,rgba(8,10,30,.88))"></div>
  {logo(60, None, 72)}
  <div class="M" style="position:absolute;left:0;right:0;top:300px;text-align:center;z-index:20;font-size:24px;color:#ffe6c8">THE TOUR · 10 STOPS · 4 JAN – 3 FEB</div>
  {path}{pins}
  <div class="glass" style="left:40px;right:40px;top:1730px;padding:22px 30px;text-align:center"><div class="M" style="font-size:20px">CHAMPION 75 · 2ND 50 · 3RD 35 · <span class="yl">LAST TWO STOPS PAY DOUBLE</span></div></div>
  <div class="tag">MOCKUP · SEASON MAP</div>
</div>"""


def card():
    st = [("POWER", 84, "#FF3D7F"), ("SPEED", 90, "#19E3C9"), ("CONTROL", 72, "#FFC93C"), ("CLUTCH", 78, "#5BFF9A")]
    bars = "".join(f'<div class="row" style="margin-top:20px"><div class="M" style="width:190px;font-size:20px">{n}</div><div class="bar" style="flex:1"><u style="width:{v}%;background:{c}"></u></div>'
                   f'<div class="D" style="width:80px;text-align:right;font-size:36px">{v}</div></div>' for n, v, c in st)
    trophies = "".join(f'<div style="text-align:center"><div style="width:96px;height:96px;border-radius:50%;margin:0 auto;background:{bg};display:flex;align-items:center;justify-content:center" class="D">{t}</div>'
                       f'<div class="M" style="font-size:14px;margin-top:10px;color:#c9cbe6">{n}</div></div>'
                       for t, n, bg in [("1ST", "NIZWA", "linear-gradient(135deg,#FFC93C,#ff8a3d)"), ("QF", "CORNICHE", "linear-gradient(135deg,#19E3C9,#1d6fe0)"),
                                        ("+2", "PIT STOP", "linear-gradient(135deg,#5BFF9A,#19a35a)"), ("?", "WAHIBA", "#2a2f52")])
    return f"""
<div class="board" id="or-card">
  {scene("sunset", 1920, False, .2)}
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(8,10,30,0),rgba(8,10,30,.5) 40%,rgba(8,10,30,.92) 62%)"></div>
  <div class="abs" style="left:50px;top:60px;z-index:20">{chip("Garage · driver 10", "y")}</div>
  <div class="abs" style="left:110px;right:110px;top:150px;height:820px;z-index:10;transform:skewX(-6deg);border-radius:28px;overflow:hidden;border:8px solid #fff;box-shadow:0 26px 0 rgba(0,0,0,.35)">
    <img src="{photo("Majdi", 860)}" style="width:118%;height:100%;object-fit:cover;object-position:center 8%;transform:skewX(6deg) translateX(-8%)"></div>
  <div class="abs" style="left:70px;top:900px;z-index:20;transform:rotate(-3deg)">{chip("Elite", "")}</div>
  <div class="D" style="position:absolute;left:60px;top:1010px;z-index:20;font-size:140px;text-shadow:0 8px 0 #FF3D7F">MAJDI</div>
  <div class="abs" style="left:60px;top:1160px;z-index:20"><span class="plate" style="font-size:30px"><i>OM</i>MAJ · 10</span></div>
  <div class="M" style="position:absolute;right:60px;top:1175px;z-index:20;font-size:20px;color:#ffe6c8;text-align:right">P10 · 24 PTS<br>RIVAL: NAWAF</div>
  <div class="abs" style="left:60px;right:60px;top:1260px;z-index:20">{bars}</div>
  <div class="abs" style="left:60px;right:60px;top:1560px;z-index:20"><div class="lbl" style="margin-bottom:18px">Trophies</div>
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px">{trophies}</div></div>
  <div class="tag">MOCKUP · DRIVER CARD</div>
</div>"""


if __name__ == "__main__":
    os.makedirs(os.path.join(SP, "showdown"), exist_ok=True)
    html = ("<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>"
            + home() + board() + finish() + pit() + tour() + card() + "</body></html>")
    open(os.path.join(SP, "showdown", "showdown-mock.html"), "w").write(html)
    print("wrote")
