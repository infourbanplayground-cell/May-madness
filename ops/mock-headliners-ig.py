# -*- coding: utf-8 -*-
"""HEADLINERS on Instagram: 1080x1350 feed posts. 1-5 are the launch, 6-8 are
what a night produces (names and scores invented, so those three are SAMPLES).
Genres stay secret until each reveal, so the announcement shows blacked-out
covers and never names one. The feed crops 4:5 to 3:4 in the grid, so nothing
that matters sits in the outer 40px.

  python3.13 ops/mock-headliners-ig.py && node ops/render-headliners.mjs ig
"""
import importlib.util
import math
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("lk", os.path.join(HERE, "ops", "mock-headliners-looks.py"))
L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
b, c, short, eq, cover = L.b, L.c, L.short, L.b.eq, L.b.cover
OR, BK, WT, PAPER, RED = b.OR, "#0B0B0C", "#F1F2F4", "#E9E3D2", "#E1261C"
CSS = L.k.CSS + ".board{height:1350px}"
W = 1080
P = lambda i, st, body: f'<div class="board" id="ig-{i}" style="{st}">{body}</div>'
foot = lambda col, l, r: f'<div class="a row" style="left:52px;right:52px;bottom:44px;justify-content:space-between;font-size:36px;font-weight:700;color:{col}"><span>{l}</span><span>{r}</span></div>'
slabs = lambda ys, u, n=60: f'<svg class="f" viewBox="0 0 1080 1350"><filter id="{u}"><feTurbulence baseFrequency=".03 .11" numOctaves="3" seed="8"/><feDisplacementMap in="SourceGraphic" scale="{n}"/></filter><g filter="url(#{u})">' + "".join(f'<path d="M-40 {y} L1120 {y - 60} L1120 {y + 50} L-40 {y + 130}Z" fill="{RED}"/>' for y in ys) + "</g></svg>"


def teaser():
    bars = "".join(f'<rect x="{i * 60 + 6}" y="{1350 - h:.0f}" width="48" height="{h:.0f}" fill="{OR}"/>' for i, h in enumerate(120 + 560 * abs(math.sin(i * .83 + .4) * math.cos(i * .31)) for i in range(18)))
    return P("1-teaser", f"background:{BK};color:{WT}", f'<svg class="f" viewBox="0 0 1080 1350">{bars}</svg><div class="a" style="left:52px;top:64px;font:236px/.95 Anton">TURN<br>IT UP</div><div class="a n" style="left:56px;top:548px;font-size:46px;font-weight:700">4 January</div><div class="a n" style="right:52px;top:548px;font-size:46px;font-weight:700">Urban Playground</div>')


def announce():
    g = ""
    for i in range(10):
        im = Image.new("RGB", (250, 250), (12, 12, 14))
        x, y = 52 + (i % 5) * 198, 646 + (i // 5) * 214
        g += f'<div class="a" style="left:{x}px;top:{y}px;width:184px;height:184px;box-shadow:0 0 0 3px {BK};overflow:hidden"><img src="{c.b64(im, "JPEG", quality=88)}" style="width:184px;display:block"><div class="a" style="left:0;right:0;top:22px;text-align:center;font:138px/1 Anton;color:{OR}">{i + 1}</div></div>'
    return P("2-announcement", f"background:{WT};color:{BK}", f'<div class="a" style="left:52px;top:56px">{eq(BK, 400, 976)}</div><div class="a n" style="left:52px;top:486px;font-size:56px;font-weight:700;letter-spacing:-.03em">Ten nights. Ten sounds. Ten albums.</div><div class="a n" style="left:52px;top:560px;font-size:40px">You won\'t know the sound until the day before.</div>{g}<div class="a" style="left:0;right:0;bottom:0;height:248px;background:{OR}"></div><div class="a" style="left:52px;bottom:52px;font-size:46px;line-height:1.16;font-weight:700">Starts Monday 4 January<br>Mondays and Wednesdays, 5:30 PM<br>Al Hail North</div>')


def howto():
    steps = "".join(f'<div class="row" style="border-top:5px solid {BK};padding:15px 0 11px"><div style="width:110px;flex:none;font:96px/1 Anton;color:{OR}">{i}</div><div style="font-size:47px;line-height:1.1;font-weight:700;letter-spacing:-.02em">{t}</div></div>' for i, t in ((1, "Every pair that plays gets a single, with their own cover."), (2, "The champions get the album, and a 14 OMR voucher each."), (3, "Arrive by 6 PM for soundcheck: +2 points.")))
    q = Image.new("RGBA", (520, 520), (0, 0, 0, 0)); c.place(q, "Hamed Amri", 180, 220, 200); c.place(q, "Nawaf Wahaibi", 360, 236, 190)
    you = f'<div class="a" style="left:280px;top:330px;width:520px;height:520px;background:{WT};transform:rotate(-4deg);box-shadow:0 24px 50px rgba(0,0,0,.4);overflow:hidden"><img src="{c.b64(c.sil(q, BK), "WEBP", quality=92)}" style="position:absolute;left:0;top:0"><div class="a n" style="left:0;right:0;top:196px;text-align:center;font:58px/1 Anton;color:{WT}">YOU &nbsp;&nbsp; YOU</div><div class="a n" style="left:0;right:0;bottom:18px;text-align:center;font:104px/1 Anton;color:{OR}">YOUR NAMES</div></div>'
    return P("3-how-it-works", f"background:{WT};color:{BK}", f'<div class="a" style="left:0;right:0;top:0;height:800px;background:{OR}"></div><div class="a" style="left:52px;top:44px;font:132px/.98 Anton">WIN THE NIGHT.<br>GET THE COVER.</div>{you}<div class="a" style="left:52px;right:52px;top:890px">{steps}</div>')


def reveal():
    return P("4-reveal-rock", f"background:{PAPER};color:{BK}", slabs((250, 340, 430, 520, 610, 700, 790), "rv", 80) + f'<div class="a n" style="left:0;right:0;top:300px;text-align:center;font:470px/1 Protest;color:#0C0B0A;transform:rotate(-7deg);text-shadow:12px 12px 0 {PAPER}">Rock</div><div class="a n" style="left:52px;top:60px;font:62px/1 Marker;background:#0C0B0A;color:{PAPER};padding:16px 26px;transform:rotate(-2deg)">Night one is</div><div class="a n" style="left:0;right:0;top:1040px;text-align:center;font:66px/1 Marker">Tomorrow, 5:30 PM</div><div class="a n" style="left:0;right:0;top:1142px;text-align:center"><span style="display:inline-block;background:{RED};color:{PAPER};font:52px/1 Marker;padding:18px 30px;transform:rotate(1.5deg)">Wear black. Bring your song.</span></div>')


def lineup():
    rows = [(180, ["Qusai & Anas"]), (142, ["Hassan & Zak"]), (122, ["Aamir & Nawaf"]), (59, ["Hamza & Omer", "Majdi & Talal"]), (53, ["Hamed & Sulieman", "Amjad & Basil"]), (45, ["Mutaz & Faris", "Jamal & Said", "Saif & A10"]), (45, ["Khalil & Mahdi", "Ali & Aziz", "Eathar & Hmod"]), (39, ["Ghassan & Siyabi", "KB7 & Wathab", "Muatasim & Yahya"])]
    o = "".join(f'<div class="n" style="font:{s}px/1.04 {"Protest" if i < 3 else "Marker"};{"margin-top:20px;" if i > 2 else ""}color:{RED if i == 1 else "#0C0B0A"}">{f" <span style=color:{RED}>/</span> ".join(x.replace("&", "&amp;") for x in r)}</div>' for i, (s, r) in enumerate(rows))
    return P("5-sample-lineup", f"background:{PAPER};color:#0C0B0A", slabs((-10, 70, 150), "lu", 60) + f'<div class="a" style="left:52px;top:52px;filter:drop-shadow(5px 6px 0 {PAPER})">{eq("#0C0B0A", 150, 620)}</div><div class="a n" style="right:44px;top:40px;font:172px/1 Protest;color:{PAPER};transform:rotate(-4deg);text-shadow:6px 6px 0 #0C0B0A">Rock</div><div class="a" style="left:0;right:0;top:330px;text-align:center">{o}</div>' + foot("#0C0B0A", '<span style="font:38px Marker">Tonight, 5:30 PM</span>', '<span style="font:38px Marker">Al Hail North</span>'))


def album():
    gr = "".join(f'<circle cx="400" cy="400" r="{r}" fill="none" stroke="#fff" stroke-opacity=".11" stroke-width="2"/>' for r in range(160, 396, 9))
    return P("6-sample-album", f"background:{RED};color:{PAPER}", f'<svg class="a" style="right:-190px;top:250px" width="800" height="800" viewBox="0 0 800 800"><circle cx="400" cy="400" r="398" fill="#0C0B0A"/>{gr}<circle cx="400" cy="400" r="146" fill="{PAPER}"/><circle cx="400" cy="400" r="15" fill="{RED}"/></svg><div class="a" style="left:52px;top:226px;box-shadow:18px 18px 0 #0C0B0A">{cover(0, 846)}</div><div class="a n" style="left:48px;top:30px;font:196px/1 Protest;color:#0C0B0A;text-shadow:5px 5px 0 {PAPER}">Out now</div><div class="a n" style="left:52px;top:1116px;font:78px/1 Marker">Hassan &amp; Zak</div><div class="a n" style="left:52px;top:1214px;font:43px/1 Marker;color:#0C0B0A">Champions of Rock night, 9-5</div><div class="a n" style="left:52px;top:1276px;font:35px/1 Marker">Album 1 of 10</div>')


def singles():
    ps = [("Qusai", "Anas", "Six Two"), ("Aamir Al Saadi", "Nawaf Wahaibi", "Six Four"), ("Hamza", "Omer Al Rusheidi", "Five Six"), ("Hamed Amri", "Sulieman", "Six Three"), ("Majdi", "Talal Hasni", "Seven Six"), ("amjad", "Basil", "Six Five"), ("Mutaz Zadjali", "Faris Namaani", "Six One"), ("Jamal Hasni", "Said Habsi", "Four Six"), ("Saif Bahlani", "A10", "Six Four")]
    bgs = [PAPER, RED, "#0C0B0A"]; g = ""
    for i, (x, y, t) in enumerate(ps):
        k = [0, 1, 2, 1, 2, 0, 2, 0, 1][i]; q = Image.new("RGBA", (540, 540), (0, 0, 0, 0)); c.place(q, y, 385, 225, 170); c.place(q, x, 180, 212, 196)
        im = c.halftone(q, 5, "#0C0B0A", 32, .72, PAPER)
        g += f'<div class="a" style="left:{(i % 3) * 360}px;top:{270 + (i // 3) * 360}px;width:360px;height:360px;background:{bgs[k]};overflow:hidden"><img src="{c.b64(im, "WEBP", quality=88)}" style="position:absolute;left:0;top:0;width:360px"><div class="a n" style="left:0;right:0;bottom:50px;text-align:center;font:80px/1 Protest;color:{RED if k != 1 else PAPER};-webkit-text-stroke:16px #0C0B0A;paint-order:stroke fill;transform:rotate(-4deg)">{t}</div><div class="a n" style="left:0;right:0;bottom:0;text-align:center;background:#0C0B0A;color:{PAPER};font:25px/1 Marker;padding:9px 0 10px">{short(x)} &amp; {short(y)}</div></div>'
    return P("7-sample-singles", f"background:{PAPER};color:#0C0B0A", f'<div class="a n" style="left:44px;top:22px;font:156px/1 Protest;color:{RED};text-shadow:5px 5px 0 #0C0B0A">The singles</div><div class="a n" style="left:52px;top:190px;font:40px/1 Marker">Everyone who played got one. Swipe for yours.</div>{g}')


def charts():
    rows = [("Hassan Salhi", 26, "New"), ("Zak", 26, "New"), ("Qusai", 21, "New"), ("Anas", 21, "New"), ("Aamir Al Saadi", 16, "New")]
    q = Image.new("RGBA", (900, 700), (0, 0, 0, 0)); c.place(q, "Hassan Salhi", 590, 330, 400)
    o = "".join(f'<div class="row" style="height:106px;border-top:5px solid {BK}"><div style="width:96px;font:82px/1 Anton">{i + 2}</div><div style="width:96px;height:96px;background:{BK};margin-right:28px;overflow:hidden"><img src="{b.hd(n, lambda im: c.duo(im, BK, WT, .8), 300, 230)}" style="width:96px;display:block"></div><div style="flex:1;font-size:50px;font-weight:700;letter-spacing:-.02em">{short(n)}</div><div style="font:70px/1 Anton">{p}</div></div>' for i, (n, p, _) in enumerate(rows[1:]))
    return P("8-sample-charts", f"background:{WT};color:{BK}", f'<div class="a" style="left:0;right:0;top:0;height:640px;background:{OR};overflow:hidden"><div class="a" data-bleed style="left:36px;top:188px;font:560px/.86 Anton">1</div><img class="a" src="{c.b64(c.halftone(q, 6, BK, 30, .8), "WEBP", quality=92)}" style="left:220px;top:20px;width:860px"></div><div class="a n" style="left:44px;top:38px;font:132px/1 Anton">THE CHARTS</div><div class="a row" style="left:0;right:0;top:640px;height:150px;background:{BK};color:{WT};padding:0 52px;justify-content:space-between"><span style="font:98px/1 Anton">HASSAN</span><span style="font:112px/1 Anton;color:{OR}">26</span></div><div class="a" style="left:52px;right:52px;top:806px">{o}</div>' + foot(BK, "After Rock night", "Next sound: revealed Tuesday"))


if __name__ == "__main__":
    open(os.path.join(c.SP, "headliners-ig.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>" + "".join(f() for f in (teaser, announce, howto, reveal, lineup, album, singles, charts)) + b.FIT)
    print("ig written")
