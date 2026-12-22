# -*- coding: utf-8 -*-
"""Screens for NOW SHOWING and DESTINATIONS (four each), built on the posters
from mock-posters.py and mock-cities.py. Everything on them is ILLUSTRATIVE.

  python3.13 ops/mock-ns-ds-boards.py && node ops/render-headliners.mjs nsboards && node ops/render-headliners.mjs dsboards
"""
import importlib.util
import math
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("cit", os.path.join(HERE, "ops", "mock-cities.py"))
d = importlib.util.module_from_spec(_s); _s.loader.exec_module(d)
p, c, short = d.p, d.c, d.short
V = c.V11
DATES = [n[3] for n in c.NIGHTS]
CSS = p.fonts() + """*{margin:0;padding:0;box-sizing:border-box}body{background:#000}.board{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'Fam';font-weight:600}
.a{position:absolute}.f{position:absolute;inset:0;width:100%;height:100%}.n{white-space:nowrap}.row{display:flex;align-items:center}.tag{position:absolute;right:24px;bottom:10px;font:600 17px Fam;opacity:.55;z-index:90}"""
COURTS = [(("Hassan Salhi", "Mutaz Zadjali"), ("Hamza", "Omer Al Rusheidi"), 5, 4), (("Aamir Al Saadi", "Nawaf Wahaibi"), ("Qusai", "Anas"), 5, 5), (("Hamed Amri", "Sulieman"), ("amjad", "Basil"), 2, 4), (("Majdi", "Talal Hasni"), ("Zak", "Faris Namaani"), 0, 1)]
TABLE = [("Qusai", 64), ("Aamir Al Saadi", 58), ("Hamza", 55), ("Hassan Salhi", 51), ("Majdi", 44), ("Hamed Amri", 41), ("Jamal Hasni", 37)]


def pic(kind, i, w):
    im = Image.open(os.path.join(V, "nowshowing/posters" if kind == "p" else "destinations/cities", f"{kind}{i + 1}.jpg")); k = min(800, int(w * 1.35))
    return f'<img src="{c.b64(im.resize((k, k * 3 // 2), Image.LANCZOS), "JPEG", quality=90)}" style="display:block;width:{w}px;height:{w * 3 // 2}px">'


def hd(n, treat, s=260, hh=176):
    q = Image.new("RGBA", (s, s), (0, 0, 0, 0)); c.place(q, n, s / 2, s * .52, hh); return c.b64(treat(q), "WEBP", quality=90)


# ---- NOW SHOWING -------------------------------------------------------------
def bulbs(w, h, step=36, r=9):
    pts = [(x, 0) for x in np.linspace(0, w, round(w / step) + 1)] + [(x, h) for x in np.linspace(0, w, round(w / step) + 1)] + [(0, y) for y in np.linspace(0, h, round(h / step) + 1)[1:-1]] + [(w, y) for y in np.linspace(0, h, round(h / step) + 1)[1:-1]]
    return "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 2.3:.0f}" fill="#FFC861" opacity=".28"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#FFF3CF"/>' for x, y in pts)


def marquee(y, h, body):
    """A lit cinema sign: red box, cream letter board, running bulbs."""
    return (f'<svg class="a" style="left:0;top:{y}px;overflow:visible" width="1080" height="{h}"><rect x="24" y="0" width="1032" height="{h}" rx="26" fill="#B3121D"/><rect x="24" y="0" width="1032" height="{h}" rx="26" fill="none" stroke="#6E0610" stroke-width="8"/><rect x="82" y="56" width="916" height="{h - 112}" rx="8" fill="#FFF6DE"/>'
            f'<g transform="translate(53 28)">{bulbs(974, h - 56)}</g></svg><div class="a" style="left:82px;top:{y + 56}px;width:916px;height:{h - 112}px;color:#17070A;text-align:center">{body}</div>')


WALL = "background:radial-gradient(90% 40% at 50% 14%,#5A1420,#22060C 78%)"


def ns_wall():
    g = ""
    for i in range(10):
        r, k = divmod(i, 4); x = 40 + k * 254 + (254 if r == 2 else 0)
        g += f'<div class="a" style="left:{x}px;top:{560 + r * 446}px;width:238px;color:#FFE9C0">{pic("p", i, 238)}<div class="row" style="justify-content:space-between;font-size:23px;margin-top:7px"><span>{p.FILMS[i][0]}</span><span>{DATES[i][4:]}</span></div></div>'
    sd = "font:400 45px/1.08 Lime;color:#FFE9C0"
    return f"""<div class="board" id="ns-wall" style="{WALL}">{marquee(40, 420, '<div class="n" style="font:400 158px/1 Anton;margin-top:34px">NOW SHOWING</div><div class="n" style="font:400 60px/1 Anton;color:#B3121D;margin-top:18px">TEN NIGHTS. TEN FILMS. YOU STAR.</div>')}
  {g}<div class="a" style="left:40px;top:1452px;width:238px;height:357px;border:5px solid #FFC861;padding:22px 18px;{sd}">Win the night, get the poster</div><div class="a" style="left:802px;top:1452px;width:238px;height:357px;background:#FFC861;color:#22060C;padding:22px 18px;font:400 45px/1.08 Lime">Doors open 4 January</div>
  <div class="tag" style="color:#fff">Mockup</div></div>"""


def ns_premiere():
    return f"""<div class="board" id="ns-premiere" style="{WALL};color:#FFE9C0">{marquee(36, 270, '<div class="n" style="font:400 128px/1 Anton;margin-top:14px">WORLD PREMIERE</div>')}
  <div class="a" style="left:150px;top:350px;width:780px;height:1130px;background:#0E0E10;border:14px solid #C99A3B;border-radius:12px;box-shadow:0 0 130px rgba(255,190,90,.45)"></div><div class="a" style="left:186px;top:384px;box-shadow:0 0 46px rgba(255,220,150,.6)">{pic("p", 0, 708)}</div>
  <div class="a" style="left:60px;right:60px;top:1520px;font-size:41px;line-height:1.24"><div class="n" style="font:400 78px/1 Lime;color:#FFC861;margin-bottom:22px">Hassan &amp; Mutaz</div>Beat the villains, Qusai &amp; Hamza, 9-5<br><span style="opacity:.75">Survived the semi 7-6. Stole the quarter 6-4.</span><br><span style="color:#FFC861">14 OMR voucher each</span></div>
  <div class="tag">Mockup, result invented</div></div>"""


def ns_live():
    ink = lambda im: c.steps(im, ["#260907", "#7A2415", "#D9622B", "#F7B23B", "#FBE9BE"], .85)
    o = ""
    for i, (l, r, x, y) in enumerate(COURTS):
        t = 420 + i * 334
        sp = "".join(f'<rect x="{k * 45 + 10}" y="{q}" width="25" height="20" rx="5" fill="#E4572B"/>' for k in range(24) for q in (10, 288))
        f = lambda q: "".join(f'<img src="{hd(n, ink)}" style="width:184px;height:184px;margin-left:{-34 if j else 0}px">' for j, n in enumerate(q))
        o += (f'<div class="a" style="left:0;top:{t}px;width:1080px;height:318px;background:#17070A"><svg class="f" viewBox="0 0 1080 318">{sp}<rect x="18" y="42" width="372" height="234" rx="6" fill="#F7B23B"/><rect x="690" y="42" width="372" height="234" rx="6" fill="#F7B23B"/><rect x="402" y="42" width="276" height="234" rx="6" fill="#FBE3A6"/></svg>'
              f'<div class="a row" style="left:30px;top:44px">{f(l)}</div><div class="a row" style="left:702px;top:44px">{f(r)}</div>'
              f'<div class="a n" style="left:18px;width:372px;top:228px;height:48px;background:#3A0F0B;color:#FBE3A6;text-align:center;font:33px/50px Rye">{short(l[0])} &amp; {short(l[1])}</div><div class="a n" style="left:690px;width:372px;top:228px;height:48px;background:#3A0F0B;color:#FBE3A6;text-align:center;font:33px/50px Rye">{short(r[0])} &amp; {short(r[1])}</div>'
              f'<div class="a n" style="left:402px;width:276px;top:58px;text-align:center;font:34px/1 Rye;color:#7A2415">Screen {i + 1}</div><div class="a n" style="left:402px;width:276px;top:104px;text-align:center;font:128px/1 Rye;color:#3A0F0B">{x}-{y}</div><div class="a n" style="left:402px;width:276px;top:232px;text-align:center;font:27px/1 Rye;color:#C4361C">{["Last bullet", "Showdown", "Riding on", "Opening scene"][i]}</div></div>')
    return f"""<div class="board" id="ns-live" style="background:#E4572B;color:#FBE3A6"><svg class="f" viewBox="0 0 1080 1920"><circle cx="540" cy="250" r="380" fill="#F7B23B"/><circle cx="540" cy="250" r="280" fill="#FBE3A6"/><path d="M0 400 L70 330 V270 H190 V330 L380 370 L760 350 L800 250 H940 L950 340 L1080 380 V1920 H0Z" fill="#6B1E12"/></svg>
  <div class="a n" style="left:0;right:0;top:96px;text-align:center;font:124px/1 Rye;color:#3A0F0B">Western night</div><div class="a n" style="left:0;right:0;top:232px;text-align:center;font:42px/1 Rye;color:#7A2415">Night one, four screens</div>{o}
  <div class="a n" style="left:0;right:0;top:1776px;text-align:center;font:46px/1 Rye">Next on screen 3</div><div class="a n" style="left:0;right:0;top:1836px;text-align:center;font:38px/1 Rye;color:#F7B23B">Jamal &amp; Said v Saif &amp; A10</div><div class="tag" style="bottom:4px">Mockup</div></div>"""


def ns_box():
    li = "".join(f'<div class="row" style="height:96px;border-top:3px solid rgba(255,200,97,.35)"><div class="n" style="width:84px;font:62px/1 Anton;color:#FFC861">{i + 2}</div><div style="width:80px;height:80px;border-radius:50%;overflow:hidden;background:#FFC861;margin-right:24px"><img src="{hd(n, lambda im: im)}" style="width:80px;display:block"></div><div style="flex:1;font-size:45px">{short(n)}</div><div style="font:60px/1 Anton">{v}</div></div>' for i, (n, v) in enumerate(TABLE[1:]))
    q = p.art(("Qusai", 400, 420, 440)).crop((0, 100, 800, 860))
    st = c.b64(c.steps(q, ["#22060C", "#7A1022", "#E0482A", "#FFC861", "#FFF6DE"], .85), "WEBP", quality=92)
    return f"""<div class="board" id="ns-box" style="{WALL};color:#FFF6DE"><img class="a" src="{st}" style="left:280px;top:60px;width:860px"><div class="a" style="left:0;right:0;top:620px;height:300px;background:linear-gradient(transparent,#2A070F)"></div>
  <div class="a" style="left:44px;top:52px;font:400 132px/.92 Anton">BOX<br>OFFICE</div><div class="a" style="left:48px;top:330px;font-size:36px;line-height:1.16;color:#FFC861">After night 6 of 10</div>
  <div class="a n" style="left:44px;top:690px;font:400 190px/1 Lime;color:#FFC861">Qusai</div><div class="a" style="right:48px;top:676px;text-align:right"><div style="font:150px/1 Anton">64</div></div><div class="a" style="left:48px;top:880px;font-size:38px">Number one, two weeks running</div>
  <div class="a" style="left:44px;right:44px;top:956px">{li}</div>
  <div class="a" style="left:44px;right:44px;top:1566px;height:262px;background:#FFC861;color:#22060C;-webkit-mask:radial-gradient(circle at 0 14px,transparent 11px,#000 12px) left/51% 28px repeat-y,radial-gradient(circle at 100% 14px,transparent 11px,#000 12px) right/51% 28px repeat-y"><div class="a" style="left:46px;top:30px;font-size:33px">Your next ticket</div><div class="a n" style="left:44px;top:72px;font:84px/1 Lalezar">Egyptian night</div><div class="a" style="left:46px;top:164px;font-size:35px;line-height:1.18">Monday 25 January<br>In your seat by 6 PM: +2</div>
  <div class="a" style="right:44px;top:52px;width:216px;height:158px;background:#B3121D;color:#FFF6DE;text-align:center;font-size:40px;line-height:1.06;padding-top:36px">Save<br>my seat</div></div><div class="tag">Mockup, figures invented</div></div>"""


# ---- DESTINATIONS ---------------------------------------------------------------
def flap(txt, s, col="#FFD84A", w=None):
    """Split-flap characters: two leaves and the seam."""
    w = w or s * .74
    return '<span class="n" style="display:inline-flex;gap:%.0fpx">' % max(2, s * .06) + "".join(
        f'<span style="position:relative;display:inline-block;width:{w:.0f}px;height:{s * 1.28:.0f}px;background:linear-gradient(#2C2F36 50%,#202329 50%);border-radius:{s * .09:.0f}px;color:{col};font:700 {s}px/{s * 1.34:.0f}px Flap;text-align:center">{ch if ch != " " else "&nbsp;"}<i style="position:absolute;left:0;right:0;top:50%;height:{max(2, s * .035):.0f}px;background:#0B0C0F"></i></span>' for ch in txt) + "</span>"


def ds_wall():
    g = ""
    for i in range(10):
        r, k = divmod(i, 4); x = 40 + k * 254 + (254 if r == 2 else 0)
        g += f'<div class="a" style="left:{x}px;top:{520 + r * 446}px;width:238px">{pic("d", i, 238)}<div class="row" style="justify-content:space-between;font-size:23px;margin-top:7px"><span>{d.CITIES[i][1]}</span><span>{DATES[i][4:]}</span></div></div>'
    return f"""<div class="board" id="ds-wall" style="background:#F3F5F7;color:#111317"><div class="a" style="left:0;right:0;top:0;height:300px;background:#0F1114;padding:52px 0 0 40px">{flap("DESTI", 124, "#FFFFFF")}</div><div class="a" style="left:0;right:0;top:230px;height:206px;background:#0F1114;padding:0 0 0 40px">{flap("NATIONS", 124, "#FFD84A")}</div>
  <div class="a n" style="left:732px;top:70px;font-size:34px;line-height:1.2;color:#fff">Ten nights.<br>Ten cities.<br>One club.</div><div class="a n" style="left:40px;top:456px;font-size:36px;font-weight:700">Play a night, get the stamp. Win it, get the poster.</div>
  {g}<div class="a" style="left:40px;top:1412px;width:238px;height:357px;background:#FFD84A;padding:24px 20px;font-size:42px;line-height:1.05;font-weight:700;letter-spacing:-.02em">Every city brings its own look, music and food.</div><div class="a" style="left:802px;top:1412px;width:238px;height:357px;background:#111317;color:#fff;padding:24px 20px;font-size:42px;line-height:1.05;font-weight:700;letter-spacing:-.02em">We land in Muscat on 3 February</div><div class="tag">Mockup</div></div>"""


def stamp(i, x, y, r, col, shape, gold=False):
    n, code, _ = d.CITIES[i]; u = f"s{i}"
    ink = "#B8860B" if gold else col
    if shape == 0:
        b = f'<circle r="118"/><circle r="104" stroke-width="3"/><path id="{u}" d="M-86 0 A86 86 0 0 1 86 0" stroke="none"/><path id="{u}b" d="M-94 0 A94 94 0 0 0 94 0" stroke="none"/><g fill="{ink}" stroke="none" text-anchor="middle"><text font-family="Right" font-size="34"><textPath href="#{u}" startOffset="50%">{n}</textPath></text><text font-family="Fam" font-weight="700" font-size="19"><textPath href="#{u}b" startOffset="50%">{"CHAMPION" if gold else "PLAYED"}</textPath></text><text font-family="Anton" font-size="56" y="20">{code}</text><text font-family="Flap" font-size="19" y="50">{DATES[i][4:].upper()}</text></g>'
    elif shape == 1:
        b = f'<rect x="-150" y="-74" width="300" height="148" rx="16"/><rect x="-139" y="-63" width="278" height="126" rx="9" stroke-width="3"/><g fill="{ink}" stroke="none" text-anchor="middle"><text font-family="Right" font-size="{52 if len(n) < 9 else 38}" y="0">{n}</text><text font-family="Flap" font-size="21" y="40">{DATES[i][4:].upper()}  {code}</text></g>'
    else:
        b = f'<path d="M-124 0 L-62 -108 H62 L124 0 L62 108 H-62Z"/><path d="M-108 0 L-54 -94 H54 L108 0 L54 94 H-54Z" stroke-width="3"/><g fill="{ink}" stroke="none" text-anchor="middle"><text font-family="Anton" font-size="60" y="8">{code}</text><text font-family="Right" font-size="26" y="-54">{n}</text><text font-family="Flap" font-size="20" y="48">{DATES[i][4:].upper()}</text></g>'
    return f'<g transform="translate({x} {y}) rotate({r}) scale(1.34)" fill="none" stroke="{ink}" stroke-width="7" filter="url(#ink)" opacity="{1 if gold else .86}">{b}</g>'


def ds_passport():
    me = hd("Majdi", lambda im: im, 420, 250)
    pat = "".join(f'<circle cx="540" cy="1360" r="{k * 34}" fill="none" stroke="#B9CDBE" stroke-width="2"/>' for k in range(1, 28))
    st = stamp(0, 230, 1010, -12, "#20386F", 0) + stamp(1, 640, 985, 7, "#C4361C", 1) + stamp(4, 880, 1200, 14, "#0E6E8C", 2) + stamp(3, 300, 1330, 8, "#B0006A", 1) + stamp(5, 270, 1640, -9, "#25407E", 2) + stamp(2, 680, 1500, -10, "", 0, True)
    return f"""<div class="board" id="ds-passport" style="background:#6B1420"><div class="a" style="left:28px;right:28px;top:28px;height:720px;background:#F6F1E3;border-radius:26px 26px 4px 4px"></div><div class="a" style="left:28px;right:28px;top:756px;bottom:28px;background:#EEF3EA;border-radius:4px 4px 26px 26px;overflow:hidden"></div>
  <svg class="f" viewBox="0 0 1080 1920"><defs><filter id="ink" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" seed="4" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -7 6.0" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in" result="a"/><feDisplacementMap in="a" in2="n" scale="5"/></filter><clipPath id="pg"><rect x="28" y="756" width="1024" height="1136" rx="20"/></clipPath></defs><g clip-path="url(#pg)">{pat}</g><g clip-path="url(#pg)">{st}</g></svg>
  <div class="a" style="left:76px;top:80px;font:52px/1 Right;color:#6B1420">Passport</div><div class="a n" style="right:76px;top:88px;font-size:32px;color:#6B1420">Urban Playground</div>
  <div class="a" style="left:76px;top:170px;width:350px;height:430px;background:#DCE8DE;overflow:hidden"><img src="{me}" style="position:absolute;left:-52px;top:-10px;width:450px"></div>
  <div class="a" style="left:470px;top:166px;right:76px;color:#17191D"><div style="font-size:28px;color:#7A6F60">Name</div><div style="font:112px/1 Right">Majdi</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:26px 20px;margin-top:32px;font-size:52px;line-height:1">{"".join(f'<div><div style="font-size:28px;color:#7A6F60;margin-bottom:8px">{k}</div>{v}</div>' for k, v in (("Cities", "6 of 10"), ("Miles", "44"), ("Won", "Marrakech"), ("Rank", "5th")))}</div></div>
  <div class="a n" style="left:76px;top:654px;font:700 31px/1.2 Flap;color:#17191D">P&lt;OMN MAJDI &lt;&lt;&lt; PLAYER 005 &lt;&lt;&lt;&lt;&lt;</div>
  <div class="a n" style="right:76px;bottom:62px;font-size:32px;color:#3B4A40">Next: Buenos Aires, 25 Jan</div><div class="tag">Mockup</div></div>"""


def ds_live():
    o = ""
    stt = [("FINAL CALL", "#FF6B4A"), ("TIE-BREAK", "#FF6B4A"), ("IN FLIGHT", "#7DF0A8"), ("BOARDING", "#7DF0A8")]
    for i, (l, r, x, y) in enumerate(COURTS):
        nm = lambda q: f"{short(q[0])}+{short(q[1])}".upper()[:15].ljust(15)
        t = 520 + i * 306
        o += (f'<div class="a" style="left:32px;right:32px;top:{t}px;height:286px;background:#15181D;border-radius:14px"></div><div class="a row" style="left:58px;right:58px;top:{t + 20}px;justify-content:space-between;color:#fff;font-size:36px"><span>Court {i + 1}</span><span style="color:{stt[i][1]};font:700 34px/1 Flap">{stt[i][0]}</span></div>'
              f'<div class="a" style="left:58px;top:{t + 72}px">{flap(nm(l), 58, "#FFFFFF", 50)}</div><div class="a" style="right:58px;top:{t + 72}px">{flap(str(x), 58, "#FFD84A", 74)}</div><div class="a" style="left:58px;top:{t + 172}px">{flap(nm(r), 58, "#FFFFFF", 50)}</div><div class="a" style="right:58px;top:{t + 172}px">{flap(str(y), 58, "#FFD84A", 74)}</div>')
    q = c.steps(p.art(("Hamza", 575, 420, 250), ("Hamed Amri", 230, 380, 290)), ["#141F47", "#20386F", "#C9493E", "#F3B59A", "#FFF6E6"], .85).crop((0, 170, 800, 700))
    return f"""<div class="board" id="ds-live" style="background:#0B0C0F"><div class="a" style="left:0;right:0;top:0;height:490px;background:#F6EBD8;overflow:hidden"><svg class="f" viewBox="0 0 1080 490"><circle cx="770" cy="260" r="220" fill="#E0342B"/></svg><img class="a" src="{c.b64(q, "WEBP", quality=92)}" style="left:500px;top:74px;width:620px"><div class="a n" style="left:44px;top:64px;font:164px/1 Right;color:#20386F">Tokyo</div><div class="a" style="left:52px;top:262px;font-size:44px;line-height:1.16;color:#20386F">Night one<br>Departures</div></div>{o}
  <div class="a row" style="left:32px;right:32px;top:1756px;height:122px;background:#FFD84A;border-radius:14px;color:#111317;padding:0 28px;justify-content:space-between;font-weight:700"><span style="font-size:38px">Now boarding, court 3</span><span style="font-size:38px">Jamal &amp; Said v Saif &amp; A10</span></div><div class="tag" style="color:#fff;bottom:4px">Mockup, scores invented</div></div>"""


def ds_pass():
    bars = "".join(f'<rect x="{x}" width="{w}" height="150" fill="#111317"/>' for x, w in zip(range(0, 900, 14), [3, 8, 5, 10, 3, 6, 9, 4, 7, 3, 10, 5] * 6))
    f = lambda k, v: f'<div><div style="font-size:29px;opacity:.65;margin-bottom:6px">{k}</div><div class="n" style="font-size:48px;line-height:1;font-weight:700">{v}</div></div>'
    return f"""<div class="board" id="ds-pass" style="background:#2A9D5C"><div class="a" style="left:56px;right:56px;top:70px;height:1130px;overflow:hidden;border-radius:34px 34px 0 0"><div style="margin-top:-196px">{pic("d", 6, 968)}</div></div>
  <div class="a" style="left:56px;right:56px;top:1200px;bottom:70px;background:#FFF9EA;border-radius:0 0 34px 34px;color:#111317;-webkit-mask:radial-gradient(circle 30px at 0 384px,transparent 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 30px at 100% 384px,transparent 98%,#000) right/51% 100% no-repeat">
   <div class="a row" style="left:46px;right:46px;top:34px;justify-content:space-between"><div style="font:118px/1 Anton">MCT</div><svg width="250" height="60" viewBox="0 0 250 60"><path d="M0 30 H250" stroke="#111317" stroke-width="4" stroke-dasharray="4 14" stroke-linecap="round"/><circle cx="125" cy="30" r="24" fill="#D8F224" stroke="#111317" stroke-width="4"/><path d="M110 12 Q124 30 110 48 M140 12 Q126 30 140 48" fill="none" stroke="#111317" stroke-width="3"/></svg><div style="font:118px/1 Anton">EZE</div></div>
   <div class="a" style="left:46px;right:46px;top:188px;display:grid;grid-template-columns:1.3fr 1fr .8fr;gap:26px">{f("Passenger", "Majdi")}{f("Date", "Mon 25 Jan")}{f("Court", "3")}</div><div class="a n" style="left:46px;top:314px;font-size:35px;font-weight:700">Check in by 6 PM for +2 miles</div>
   <div class="a" style="left:46px;right:46px;top:382px;border-top:5px dashed #111317;opacity:.5"></div><svg class="a" style="left:46px;top:424px" width="876" height="150">{bars}</svg></div><div class="tag" style="color:#fff">Mockup</div></div>"""


if __name__ == "__main__":
    for n, fs in (("nsboards", (ns_wall, ns_premiere, ns_live, ns_box)), ("dsboards", (ds_wall, ds_passport, ds_live, ds_pass))):
        open(os.path.join(c.SP, f"headliners-{n}.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>" + "".join(f() for f in fs))
    print("boards written")
