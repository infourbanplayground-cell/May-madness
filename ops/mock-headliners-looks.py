# -*- coding: utf-8 -*-
"""HEADLINERS: the kiosk's main screen in the first four looks (Disco is in
mock-headliners-kiosk.py), the walk-out and the awards night. The CONTROLS never
move between looks: courts on top, what is next, Enter a score / Soundcheck / Fix,
then five tabs, at the same coordinates every night. ILLUSTRATIVE figures.

  python3.13 ops/mock-headliners-looks.py && node ops/render-headliners.mjs looks
"""
import importlib.util
import math
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("ki", os.path.join(HERE, "ops", "mock-headliners-kiosk.py"))
k = importlib.util.module_from_spec(_s); _s.loader.exec_module(k)
b, c, short = k.b, k.c, k.short
C4 = k.COURTS
NEXT = (("Court 3", "Jamal &amp; Said v Saif &amp; A10"), ("Court 1", "Khalil &amp; Mahdi v Ali &amp; Aziz"))


def dock(bg, a, ai, s, si, f, tab, ti, font, r=22, size=50, labels=("Enter a score", "Soundcheck", "Fix a<br>score"), tabs=("Tables", "Bracket", "Tonight", "Charts", "Crew"), ex=""):
    tb = "".join(f'<div class="bt" style="height:104px;font-size:34px;color:{ti}">{t}</div>' for t in tabs)
    return (f'<div class="a" style="left:0;right:0;bottom:0;height:292px;background:{bg}"><div class="a bt n" style="left:32px;top:26px;width:480px;height:136px;background:{a};color:{ai};border-radius:{r}px;font:{size}px/1 {font};{ex}">{labels[0]}</div><div class="a bt" style="left:530px;top:26px;width:276px;height:136px;background:{s};color:{si};border-radius:{r}px;font-size:40px">{labels[1]}</div>'
            f'<div class="a bt" style="left:824px;top:26px;width:224px;height:136px;border:4px solid {f};color:{f};border-radius:{r}px;font-size:36px;line-height:1.05">{labels[2]}</div><div class="a" style="left:0;right:0;bottom:0;display:grid;grid-template-columns:repeat(5,1fr);background:{tab}">{tb}</div></div>')


def nxt(bg, ink, font, title="Next on stage", r=26, line=None, size=52):
    rows = "".join(f'<div class="row" style="justify-content:space-between;font-size:37px;line-height:1;padding:17px 0;border-top:3px solid {line or ink}"><span>{x}</span><span>{y}</span></div>' for x, y in NEXT)
    return f'<div class="a" style="left:32px;right:32px;top:1318px;height:284px;background:{bg};color:{ink};border-radius:{r}px;padding:26px 34px"><div class="n" style="font:{size}px/1.05 {font};margin-bottom:16px">{title}</div>{rows}</div>'


def rock():
    ht = lambda im: c.halftone(im, 4, "#0C0B0A", 32, .72, "#E9E3D2")
    o = ""
    for i, (l, r, x, y) in enumerate(C4):
        t = 306 + i * 252
        f = lambda q: "".join(f'<img src="{b.hd(n, ht, 280, 196)}" style="width:186px;height:186px;margin-left:{-10 if j else 0}px">' for j, n in enumerate(q))
        nm = lambda q, s, d: f'<div class="a n" style="{s}:32px;top:{t + 172}px;width:374px;text-align:center;font:33px/1 Marker;background:#0C0B0A;color:#E9E3D2;padding:11px 0 13px;transform:rotate({d}deg)">{short(q[0])} &amp; {short(q[1])}</div>'
        o += (f'<div class="a row" style="left:40px;top:{t - 8}px">{f(l)}</div><div class="a row" style="right:40px;top:{t - 8}px">{f(r)}</div>{nm(l, "left", -1.2 if i % 2 else 1)}{nm(r, "right", 1.1 if i % 2 else -1)}'
              f'<div class="a n" style="left:410px;right:410px;top:{t + 8}px;text-align:center;font:36px/1 Marker">Court {i + 1}</div><div class="a n" style="left:380px;right:380px;top:{t + 46}px;text-align:center;font:158px/1 Protest;color:#E1261C;text-shadow:5px 5px 0 #0C0B0A">{x}-{y}</div>')
    sl = "".join(f'<path d="M-40 {y} L1120 {y - 60} L1120 {y + 40} L-40 {y + 120}Z" fill="#E1261C"/>' for y in (40, 130, 1690, 1800, 1900))
    return f"""<div class="board" id="hl-look-rock" style="background:#E9E3D2;color:#0C0B0A"><svg class="f" viewBox="0 0 1080 1920"><filter id="rr"><feTurbulence baseFrequency=".03 .11" numOctaves="3" seed="8"/><feDisplacementMap in="SourceGraphic" scale="60"/></filter><g filter="url(#rr)">{sl}</g></svg>
  <div class="a n" style="left:36px;top:6px;font:236px/1 Protest;transform:rotate(-3deg);text-shadow:6px 6px 0 #E9E3D2">Rock</div><div class="a n" style="right:36px;top:40px;font:70px/1 Marker;background:#0C0B0A;color:#E9E3D2;padding:14px 24px">18:42</div><div class="a n" style="right:36px;top:170px;font:32px/1 Marker;background:#E9E3D2;padding:10px 16px">Tap your court to add a score</div>{o}
  {nxt("#0C0B0A", "#E9E3D2", "Marker", r=0, line="#E1261C", size=48)}{dock("#E1261C", "#0C0B0A", "#E9E3D2", "#E9E3D2", "#0C0B0A", "#E9E3D2", "#0C0B0A", "#E9E3D2", "Protest", 0, 74)}<div class="tag" style="color:#fff;bottom:2px">Mockup</div></div>"""


GOLD = "background:linear-gradient(180deg,#FFF6C9 0%,#F6CE55 28%,#A86A10 50%,#FFE58A 54%,#D49A24 78%,#7A4708 100%)"


def hiphop():
    gt = GOLD + ";-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 4px 0 #1C0F02) drop-shadow(0 8px 8px rgba(0,0,0,.6))"
    rays = "".join(f'<path d="M540 330 L{540 + 2400 * math.cos(math.radians(a)):.0f} {330 + 2400 * math.sin(math.radians(a)):.0f} L{540 + 2400 * math.cos(math.radians(a + 6)):.0f} {330 + 2400 * math.sin(math.radians(a + 6)):.0f}Z" fill="#0B3FA8"/>' for a in range(0, 360, 12))
    o = ""
    for i, (l, r, x, y) in enumerate(C4):
        t = 312 + i * 250
        f = lambda q: "".join(f'<img src="{b.hd(n, lambda im: c.sticker(im, 5), 280, 190)}" style="width:176px;height:176px;margin-left:{-8 if j else 0}px">' for j, n in enumerate(q))
        ch = lambda x0, x1: "".join(f'<ellipse cx="{x0 + (x1 - x0) * u / 9:.0f}" cy="{-34 + 26 * math.sin(math.pi * .5 * u / 9):.0f}" rx="13" ry="9" fill="none" stroke="url(#gd)" stroke-width="7" transform="rotate({u * 6 * (1 if x1 > x0 else -1)} {x0 + (x1 - x0) * u / 9:.0f} {-34 + 26 * math.sin(math.pi * .5 * u / 9):.0f})"/>' for u in range(10))
        st = "".join(f'<circle cx="{120 + 104 * math.cos(math.radians(a)):.0f}" cy="{116 + 104 * math.sin(math.radians(a)):.0f}" r="6" fill="#fff"/>' for a in range(0, 360, 15))
        o += (f'<div class="a" style="left:32px;right:32px;top:{t}px;height:232px;background:rgba(3,14,48,.72);border-radius:18px;border:4px solid #F6CE55"></div><div class="a row" style="left:46px;top:{t - 12}px">{f(l)}</div><div class="a row" style="right:46px;top:{t - 12}px">{f(r)}</div>'
              f'<div class="a n" style="left:32px;width:404px;top:{t + 166}px;text-align:center;font:42px/1.3 Anton;color:#fff">{short(l[0])} &amp; {short(l[1])}</div><div class="a n" style="right:32px;width:404px;top:{t + 166}px;text-align:center;font:42px/1.3 Anton;color:#fff">{short(r[0])} &amp; {short(r[1])}</div>'
              f'<svg class="a" style="left:420px;top:{t - 2}px" width="240" height="236" viewBox="0 0 240 236"><defs><linearGradient id="gd" x2="0" y2="1"><stop offset="0" stop-color="#FFF6C9"/><stop offset=".3" stop-color="#F6CE55"/><stop offset=".52" stop-color="#A86A10"/><stop offset=".56" stop-color="#FFE58A"/><stop offset="1" stop-color="#7A4708"/></linearGradient></defs><circle cx="120" cy="116" r="114" fill="url(#gd)"/>{st}<circle cx="120" cy="116" r="93" fill="#0A0A0C"/></svg>'
              f'<div class="a n" style="left:420px;width:240px;top:{t + 44}px;text-align:center;font:96px/1 Fraktur;{gt}">{x}-{y}</div><div class="a n" style="left:420px;width:240px;top:{t + 146}px;text-align:center;font:26px/1 Anton;color:#F6CE55">Court {i + 1}</div>')
    return f"""<div class="board" id="hl-look-hiphop" style="background:#1560E0;color:#fff"><svg class="f" viewBox="0 0 1080 1920">{rays}</svg><div class="a n" style="left:34px;top:14px;font:200px/1 Fraktur;{gt}">Hip-hop</div><div class="a n" style="right:36px;top:44px;font:64px/1 Anton;background:#0A0A0C;color:#F6CE55;border:4px solid #F6CE55;border-radius:14px;padding:12px 22px 16px">18:42</div><div class="a n" style="left:44px;top:240px;font:36px/1 Anton">Night 3. Tap your court to add a score.</div>{o}
  {nxt("#0A0A0C", "#fff", "Fraktur", "Next up", 18, "#F6CE55", 66)}{dock("#030E30", GOLD.split(":", 1)[1], "#1C0F02", "#fff", "#030E30", "#F6CE55", "#0A0A0C", "#F6CE55", "Fraktur", 18, 74)}<div class="tag" style="bottom:2px">Mockup</div></div>"""


def khaliji():
    AR = "٠١٢٣٤٥٦٧٨٩"; lab = ["#E08A1E", "#A3161A", "#0E8379", "#2B3F8C"]; o = ""
    for i, (l, r, x, y) in enumerate(C4):
        px, py = 36 + (i % 2) * 514, 318 + (i // 2) * 494
        reel = lambda cx, g: f'<circle cx="{cx}" cy="272" r="{30 + g * 7}" fill="#3A1E12"/><circle cx="{cx}" cy="272" r="25" fill="#15110F" stroke="#F4E6C3" stroke-width="4"/>' + "".join(f'<rect x="{cx - 4}" y="250" width="8" height="13" fill="#F4E6C3" transform="rotate({a} {cx} 272)"/>' for a in range(0, 360, 60))
        hs = "".join(f'<img src="{b.hd(n, lambda im: im, 300, 226)}" class="a" style="left:{q}px;top:-12px;width:126px;height:126px">' for n, q in zip((*l, *r), (14, 112, 254, 352)))
        o += f"""<div class="a" style="left:{px}px;top:{py}px;width:494px;height:490px">{hs}<svg class="a" style="left:0;top:104px" width="494" height="392" viewBox="0 0 494 392"><rect width="494" height="386" rx="22" fill="#15110F"/><rect x="26" y="66" width="442" height="254" rx="10" fill="#F4E6C3"/><rect x="26" y="146" width="442" height="16" fill="{lab[i]}"/><rect x="26" y="168" width="442" height="7" fill="{lab[(i + 1) % 4]}"/><rect x="66" y="196" width="362" height="112" rx="56" fill="#15110F"/><clipPath id="kw{i}"><rect x="70" y="200" width="354" height="104" rx="52"/></clipPath><g clip-path="url(#kw{i})"><g transform="translate(0 -20)">{reel(132, x)}{reel(362, y)}</g></g><path d="M96 386 L118 338 H376 L398 386Z" fill="#2B231E"/></svg>
          <div class="a row n" style="left:42px;right:42px;top:192px;justify-content:space-between;font-size:24px;font-weight:700;color:#15110F"><span>{short(l[0])} &amp; {short(l[1])}</span><span>{short(r[0])} &amp; {short(r[1])}</span></div><div class="a n" style="left:170px;right:170px;top:312px;text-align:center;font:92px/1 Lalezar;color:#FFE14D">{x}:{y}</div><div class="a n" style="left:0;right:0;top:449px;text-align:center;font:36px/1 Lalezar;color:#FFE14D">ملعب {AR[i + 1]}</div></div>"""
    sd = f'<svg class="a" style="left:0;top:0" viewBox="0 0 1000 96" width="1080" height="104">{c.sadu(0)}</svg>'
    return f"""<div class="board" id="hl-look-khaliji" style="background:radial-gradient(90% 60% at 50% 26%,#FFCB86,#F08E4B 34%,#0E8379 92%);color:#fff">{sd}<div class="a n" style="right:36px;top:120px;font:150px/1.1 Lalezar;color:#FFE14D;-webkit-text-stroke:16px #A3161A;paint-order:stroke fill">ليلة خليجية</div><div class="a n" style="left:36px;top:132px;font:64px/1 Lalezar;background:#A3161A;color:#FFE14D;border-radius:16px;padding:16px 24px 10px">18:42</div><div class="a n" style="left:36px;top:240px;font-size:33px;font-weight:700;color:#5A1010">Tap your court</div>{o}
  {nxt("#F4E6C3", "#5A1010", "Lalezar", 'Next on stage <span style="float:right">الأغنية القادمة</span>', 20, "#A3161A", 50)}{dock("#063E3A", "#FFE14D", "#5A1010", "#F4E6C3", "#5A1010", "#FFE14D", "#A3161A", "#FFF1C8", "Lalezar", 20, 60, ("Enter a score", "Soundcheck", "Fix a<br>score"))}<div class="tag" style="bottom:2px">Mockup</div></div>"""


def walkout():
    q = Image.new("RGBA", (1080, 1300), (0, 0, 0, 0)); c.place(q, "Anas", 790, 560, 380); c.place(q, "Qusai", 330, 520, 470)
    a = np.asarray(q).astype(np.float32); im = c.out(a[..., :3] * .92, a[..., 3] / 255 * np.clip((1240 - np.arange(1300)[:, None]) / 260, 0, 1))
    beams = "".join(f'<path d="M{x} -20 L{x + d - 150} 1500 L{x + d + 150} 1500Z" fill="url(#wb)"/>' for x, d in ((90, 420), (330, 120), (560, 330), (740, -330), (900, -60), (1040, -420)))
    r = np.random.default_rng(3); cr = "".join(f'<circle cx="{r.uniform(0, 1080):.0f}" cy="{1180 + 720 * r.random() ** .8:.0f}" r="{r.uniform(1.5, 5):.1f}" fill="#fff" opacity="{r.uniform(.2, .9):.2f}"/>' for _ in range(420))
    bars = "".join(f'<rect x="{i * 25}" y="{75 - h / 2:.0f}" width="15" height="{h:.0f}" rx="7" fill="#fff"/>' for i, h in enumerate(24 + 118 * abs(math.sin(i * .7) * math.cos(i * .21 + .6)) for i in range(40)))
    return f"""<div class="board" id="hl-walkout" style="background:radial-gradient(70% 45% at 50% 32%,#DCEBFF,#3E7BFF 40%,#071A4A 80%,#030814);color:#fff"><svg class="f" viewBox="0 0 1080 1920"><defs><linearGradient id="wb" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>{beams}</svg><img class="a" src="{c.b64(im, "WEBP", quality=93)}" style="left:0;top:150px;width:1080px;filter:drop-shadow(0 0 30px rgba(255,255,255,.8))"><div class="a" style="left:0;right:0;top:1040px;bottom:0;background:linear-gradient(transparent,#030814 26%)"></div><svg class="f" viewBox="0 0 1080 1920">{cr}</svg>
  <div class="a n" style="left:0;right:0;top:58px;text-align:center;font:104px/1 Anton;color:#fff;text-shadow:0 7px 0 #071A4A,0 0 26px #071A4A">Walking out now</div><div class="a n" style="left:0;right:0;top:1206px;text-align:center;font:262px/1 Anton;text-shadow:0 10px 0 #071A4A">Qusai</div><div class="a n" style="left:0;right:0;top:1466px;text-align:center;font:150px/1 Anton">&amp; Anas</div>
  <svg class="a" style="left:40px;top:1662px" width="1000" height="150" viewBox="0 0 990 150">{bars}</svg><div class="a n" style="left:0;right:0;top:1826px;text-align:center;font-size:42px">Their song. Their final.</div><div class="tag">Mockup</div></div>"""


def awards():
    GR = "linear-gradient(118deg,#8F6414,#F7DE8E 22%,#C6922B 38%,#FFF1B8 52%,#B67F1E 68%,#F2D27A 84%,#8A5D10)"
    def disc(n, s):
        gv = "".join(f'<circle cx="100" cy="100" r="{r}" fill="none" stroke="#6E4708" stroke-opacity=".5" stroke-width=".8"/>' for r in range(64, 98, 4))
        return f'<div style="position:relative;width:{s}px;height:{s}px;border-radius:50%;background:{GR};overflow:hidden;box-shadow:0 14px 34px rgba(0,0,0,.6)"><svg class="f" viewBox="0 0 200 200">{gv}</svg><img src="{b.hd(n, lambda im: c.engrave(im, "#1B1003", 5, 14, 4), 460, 300)}" style="position:absolute;left:{s * .13:.0f}px;top:{s * .15:.0f}px;width:{s * .74:.0f}px"></div>'
    small = "".join(f'<div class="a" style="left:{60 + (i % 2) * 490}px;top:{1096 + (i // 2) * 378}px;width:470px;text-align:center"><div style="width:230px;margin:0 auto">{disc(n, 230)}</div><div class="n" style="font-size:36px;color:#C99A3B;margin-top:14px">{t}</div><div class="n" style="font:900 50px/1.1 Bodoni;font-style:italic;color:#FBE9B4">{w}</div></div>'
                    for i, (n, t, w) in enumerate((("Hamza", "Best new artist", "Hamza"), ("Jamal Hasni", "Best duo", "Jamal &amp; Talal"), ("Majdi", "Biggest comeback", "Majdi"), ("Zak", "Crowd favourite", "Zak"))))
    return f"""<div class="board" id="hl-awards" style="background:radial-gradient(80% 46% at 50% 34%,#4A3208,#1B1003 60%,#0D0801);color:#FBE9B4"><div class="a n" style="left:0;right:0;top:66px;text-align:center;font:900 148px/1 Bodoni;font-style:italic;letter-spacing:-.03em;background:{GR};-webkit-background-clip:text;color:transparent">The Encores</div><div class="a n" style="left:0;right:0;top:232px;text-align:center;font-size:38px">Awards night, 3 February</div>
  <div class="a" style="left:285px;top:330px">{disc("Aamir Al Saadi", 510)}</div><div class="a n" style="left:0;right:0;top:872px;text-align:center;font-size:42px;color:#C99A3B">Artist of the season</div><div class="a n" style="left:0;right:0;top:926px;text-align:center;font:900 128px/1.1 Bodoni;font-style:italic">Aamir</div>{small}<div class="tag">Mockup, winners invented</div></div>"""


if __name__ == "__main__":
    open(os.path.join(c.SP, "headliners-looks.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{k.CSS}</style>" + "".join(f() for f in (rock, hiphop, khaliji, walkout, awards)))
    print("looks written")
