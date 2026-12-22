# -*- coding: utf-8 -*-
"""HEADLINERS: the four launch stories, 1080x1920, READY TO POST. Each one is a thing a band
puts out. Teaser and announcement are the owner's pick, 22 Dec 2026 (sound bars and the
ten tiles: "I like these two"); 3 and 4 are an album with its track list and a gig poster. Figures are read from
headliners-season.json. Instagram covers about the top 220px and bottom 300px, so all
type sits between. Story 4 NAMES THE GENRE: not before Sun 3 Jan, 12 noon.

  python3.13 ops/headliners-stories.py && node ops/render-headliners.mjs stories
"""
import datetime, importlib.util, json, math, os
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("ig", os.path.join(HERE, "ops", "mock-headliners-ig.py")); I = importlib.util.module_from_spec(_s); _s.loader.exec_module(I)
b, c, eq = I.b, I.c, I.eq; OR, BK, WT, PAPER, RED = I.OR, I.BK, I.WT, I.PAPER, I.RED
T = json.load(open(os.path.join(HERE, "headliners-season.json"))); D = datetime.date.fromisoformat
N = [D(x) for x in T["nights"]]; d1, dn = N[0], N[-1]; pool = T["voucher"] * 2 * len(N) + sum(T["seasonPrizes"])
assert len(N) == 10 and T["time"] == "17:30" and T["genres"][0]["genre"] == "Rock"
S = lambda i, st, body: f'<div class="board" id="{i}" style="{st}">{body}</div>'
F = lambda px, w=700: f"font:{w} {px}px/1.22 Fam;letter-spacing:-.02em"
file = lambda p: c.b64(Image.open(os.path.join(HERE, "brand/headliners/looks/n1", p)).convert("RGBA"), "WEBP", quality=90)


def vinyl(cx, cy, r, label, body, seed=0):
    g = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r * (.40 + .575 * i / 58):.1f}" fill="none" stroke="#fff" stroke-opacity="{.30 if i % 13 == 12 else .10 if i % 2 else .05}" stroke-width="{1.6 if i % 13 == 12 else 2.2}"/>' for i in range(59))
    sheen = f"conic-gradient(from {20 + seed}deg,transparent 0 6%,rgba(255,255,255,.05) 9%,rgba(255,255,255,.30) 13%,rgba(255,255,255,.05) 17%,transparent 21% 55%,rgba(255,255,255,.04) 59%,rgba(255,255,255,.24) 63%,rgba(255,255,255,.04) 67%,transparent 71%)"
    return (f'<div class="a" style="left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px;border-radius:50%;background:#0A0A0B;box-shadow:0 30px 70px rgba(0,0,0,.5)"></div><svg class="f" viewBox="0 0 1080 1920">{g}</svg>'
            f'<div class="a" style="left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px;border-radius:50%;background:{sheen}"></div>'
            f'<div class="a" style="left:{cx - r * .37}px;top:{cy - r * .37}px;width:{r * .74}px;height:{r * .74}px;border-radius:50%;background:{label}"></div>{body}<div class="a" style="left:{cx - r * .028}px;top:{cy - r * .028}px;width:{r * .056}px;height:{r * .056}px;border-radius:50%;background:{WT}"></div>')


def teaser():
    bars = "".join(f'<rect x="{i * 60 + 6}" y="{1920 - h:.0f}" width="48" height="{h:.0f}" fill="{OR}"/>' for i, h in enumerate(300 + 520 * abs(math.sin(i * .83 + .4) * math.cos(i * .31)) for i in range(18)))
    return S("story-1-teaser", f"background:{BK};color:{WT}", f'<svg class="f" viewBox="0 0 1080 1920">{bars}</svg><div class="a" style="left:60px;top:240px;font:330px/.98 Anton">TURN<br>IT UP</div><div class="a n" style="left:66px;top:920px;{F(66)}">{d1:%A} {d1.day} {d1:%B}</div>')


def tour():
    tiles = "".join(f'<div class="a" style="left:{60 + (i % 5) * 194}px;top:{1010 + (i // 5) * 194}px;width:182px;height:182px;background:{(BK, OR)[i % 2]};color:{(OR, BK)[i % 2]};text-align:center;font:142px/1.24 Anton">{i + 1}</div>' for i in range(10))
    return S("story-2-announcement", f"background:{WT};color:{BK}", f'<div class="a" style="left:52px;top:240px">{eq(BK, 470, 976)}</div><div class="a" style="left:60px;right:60px;top:745px;{F(62)}">Ten nights. Ten sounds.<br>You find out the day before.</div>{tiles}<div class="a" style="left:60px;right:60px;top:1424px;{F(48, 600)}">Mondays and Wednesdays, 5:30 PM<br>{d1.day} {d1:%B} to {dn.day} {dn:%B}, {T["venue"]}</div>')


def album():
    q = Image.new("RGBA", (700, 700), (0, 0, 0, 0)); c.place(q, "Hamza", 474, 316, 236); c.place(q, "Hamed Amri", 236, 286, 262)
    cov = f'<div class="a" style="left:60px;top:226px;width:660px;height:660px;background:{OR};overflow:hidden;transform:rotate(-2.5deg);box-shadow:0 26px 60px rgba(0,0,0,.55)"><img src="{c.b64(c.sil(q, BK), "WEBP", quality=92)}" style="position:absolute;left:-20px;top:0"><div class="a n" style="left:0;right:0;top:486px;text-align:center;font:134px/1 Anton;color:{WT}">Your names</div></div>'
    tr = "".join(f'<div class="row" style="border-top:4px solid {WT};padding:15px 0 14px;{F(45, 600)}"><span style="width:74px;flex:none;font:50px/1 Anton;color:{OR}">{i}</span><span>{t}</span></div>' for i, t in enumerate(("Bring a partner", "Every pair gets its own single", "Win the night and the album is yours", f"{T['voucher']} OMR voucher for each champion"), 1))
    return S("story-3-how-it-works", f"background:#17181A;color:{WT}", vinyl(706, 560, 316, WT, "", 60) + cov + f'<div class="a n" style="left:60px;top:948px;font:118px/1 Anton">Win the night.</div><div class="a n" style="left:60px;top:1072px;font:118px/1 Anton;color:{OR}">Get the cover.</div><div class="a" style="left:60px;right:60px;top:1236px">{tr}</div>')


def rock():
    ht = lambda im: c.halftone(im, 9, "#0C0B0A", 32, .72, PAPER)
    q = Image.new("RGBA", (1080, 1300), (0, 0, 0, 0))
    for n, x, y, h in (("Zak", 330, 300, 236), ("Qusai", 760, 292, 246), ("Hamza", 960, 430, 262), ("Hassan Salhi", 160, 440, 262)): c.place(q, n, x, y, h)
    band = "".join(f'<path d="M-40 {y} L1120 {y - 60} L1120 {y + 50} L-40 {y + 130}Z" fill="{RED}"/>' for y in range(420, 1010, 90))
    return S("story-4-reveal-rock", f"background:{PAPER};color:#0C0B0A", f'<img class="f" src="{file("paper.webp")}" style="width:1080px;height:1920px"><svg class="f" viewBox="0 0 1080 1920"><filter id="sr"><feTurbulence baseFrequency=".03 .11" numOctaves="3" seed="8"/><feDisplacementMap in="SourceGraphic" scale="80"/></filter><g filter="url(#sr)">{band}</g></svg>'
             f'<div class="a n" style="left:0;right:0;top:232px;text-align:center;font:84px/1 Marker">Night one is</div><img class="a" src="{c.b64(ht(q), "WEBP", quality=90)}" style="left:0;top:270px;width:1080px;-webkit-mask-image:linear-gradient(#000 0 760px,transparent 860px)">'
             f'<div class="a n" style="left:0;right:0;top:860px;text-align:center;font:430px/1 Protest;color:{RED};transform:rotate(-6deg);text-shadow:12px 12px 0 #0C0B0A">Rock</div><div class="a" style="left:-20px;right:-20px;top:1330px;background:#0C0B0A;color:{PAPER};text-align:center;font:62px/1.2 Marker;padding:20px 0 26px;transform:rotate(-1.4deg)">Wear black. Bring your song.</div><div class="a n" style="left:0;right:0;top:1500px;text-align:center;{F(50)}">Tomorrow, 5:30 PM, {T["venue"]}</div>')


# the other versions of 1 and 2: the spinning record, the poster with every date
def record():
    lab = f'<div class="a n" style="left:0;right:0;top:896px;text-align:center;font:86px/1 Anton;color:{BK}">4 January</div><div class="a" style="left:0;right:0;top:1108px;text-align:center;{F(34)};color:{BK}">Side A. Play loud.</div>'
    return S("story-1b-record", f"background:{OR};color:{BK}", f'<div class="a n" style="left:0;right:0;top:244px;text-align:center;font:206px/1 Anton">Turn it up</div>' + vinyl(540, 1050, 610, WT, lab))


def dates():
    row = lambda i, d: f'<div class="row" style="justify-content:space-between;border-top:4px solid {WT};height:81px;font:55px/1 Anton"><span style="width:330px">{d:%a} {d.day} {d:%b}</span><span style="color:{OR}">Night {i}</span><span style="width:330px;text-align:right">{"?" * 5}</span></div>'
    return S("story-2b-dates", f"background:{BK};color:{WT}", f'<div class="a" style="left:0;right:0;top:0;height:610px;background:{OR}"></div><div class="a" style="left:52px;top:226px">{eq(BK, 330, 976)}</div><div class="a" style="left:60px;right:60px;top:640px;{F(47)}">Ten nights. Ten sounds. Each one stays secret until the day before.</div>'
             f'<div class="a" style="left:60px;right:60px;top:778px">{"".join(row(i + 1, d) for i, d in enumerate(N))}<div style="border-top:4px solid {WT}"></div></div>')


if __name__ == "__main__":
    open(os.path.join(c.SP, "headliners-stories.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{I.L.k.CSS}</style>" + "".join(f() for f in (teaser, tour, album, rock, record, dates)) + b.FIT)
    print("stories written, pool", pool)
