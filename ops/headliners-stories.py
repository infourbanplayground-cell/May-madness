# -*- coding: utf-8 -*-
"""HEADLINERS: the four launch stories, 1080x1920, READY TO POST (every figure is read
from headliners-season.json). Instagram covers about the top 220px and the bottom 300px
of a story, so all type sits between 230 and 1610. The gaps left for stickers are in
STORIES.txt. Story 4 NAMES THE GENRE: not before Sun 3 Jan.

  python3.13 ops/headliners-stories.py && node ops/render-headliners.mjs stories
"""
import datetime, importlib.util, json, math, os
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("ig", os.path.join(HERE, "ops", "mock-headliners-ig.py")); I = importlib.util.module_from_spec(_s); _s.loader.exec_module(I)
b, c, eq = I.b, I.c, I.eq; OR, BK, WT, PAPER, RED = I.OR, I.BK, I.WT, I.PAPER, I.RED
T = json.load(open(os.path.join(HERE, "headliners-season.json"))); D = datetime.date.fromisoformat
d1, dn = D(T["nights"][0]), D(T["nights"][-1]); pool = T["voucher"] * 2 * len(T["nights"]) + sum(T["seasonPrizes"])
assert len(T["nights"]) == 10 and T["time"] == "17:30" and T["genres"][0]["genre"] == "Rock"
S = lambda i, st, body: f'<div class="board" id="{i}" style="{st}">{body}</div>'
F = lambda px, w=700: f"font:{w} {px}px/1.22 Fam;letter-spacing:-.02em"


def teaser():
    bars = "".join(f'<rect x="{i * 60 + 6}" y="{1920 - h:.0f}" width="48" height="{h:.0f}" fill="{OR}"/>' for i, h in enumerate(300 + 520 * abs(math.sin(i * .83 + .4) * math.cos(i * .31)) for i in range(18)))
    return S("story-1-teaser", f"background:{BK};color:{WT}", f'<svg class="f" viewBox="0 0 1080 1920">{bars}</svg><div class="a" style="left:60px;top:240px;font:330px/.98 Anton">TURN<br>IT UP</div><div class="a n" style="left:66px;top:920px;{F(66)}">{d1:%A} {d1.day} {d1:%B}</div>')


def announce():
    tiles = "".join(f'<div class="a" style="left:{60 + (i % 5) * 194}px;top:{1010 + (i // 5) * 194}px;width:182px;height:182px;background:{(BK, OR)[i % 2]};color:{(OR, BK)[i % 2]};text-align:center;font:142px/1.24 Anton">{i + 1}</div>' for i in range(10))
    return S("story-2-announcement", f"background:{WT};color:{BK}", f'<div class="a" style="left:52px;top:240px">{eq(BK, 470, 976)}</div><div class="a" style="left:60px;right:60px;top:745px;{F(62)}">Ten nights. Ten sounds.<br>You find out the day before.</div>{tiles}<div class="a" style="left:60px;right:60px;top:1424px;{F(48, 600)}">Mondays and Wednesdays, 5:30 PM<br>{d1.day} {d1:%B} to {dn.day} {dn:%B}, {T["venue"]}</div>')


def howto():
    q = Image.new("RGBA", (620, 620), (0, 0, 0, 0)); c.place(q, "Hamed Amri", 214, 262, 240); c.place(q, "Hamza", 430, 282, 226)
    cov = f'<div class="a" style="left:230px;top:610px;width:620px;height:620px;background:{WT};transform:rotate(-4deg);overflow:hidden"><img src="{c.b64(c.sil(q, BK), "WEBP", quality=92)}" style="position:absolute;left:0;top:0"><div class="a n" style="left:0;right:0;top:470px;text-align:center;font:104px/1 Anton;color:{WT}">YOUR NAMES</div></div>'
    return S("story-3-how-it-works", f"background:{OR};color:{BK}", f'<div class="a" style="left:60px;top:236px;font:168px/1.02 Anton">Win the night.<br>Get the cover.</div>{cov}<div class="a" style="left:60px;right:60px;top:1296px;{F(52)}">Every pair that plays gets a single.<br>The champions get the album.</div><div class="a" style="left:60px;right:60px;top:1460px;{F(44, 600)}">{T["entry"]} OMR each. {T["voucher"]} OMR voucher for each winner.<br>{pool} OMR prize pool over the season.</div>')


def reveal():
    sl = "".join(f'<path d="M-40 {y} L1120 {y - 60} L1120 {y + 50} L-40 {y + 130}Z" fill="{RED}"/>' for y in range(480, 1180, 90))
    return S("story-4-reveal-rock", f"background:{PAPER};color:#0C0B0A", f'<svg class="f" viewBox="0 0 1080 1920"><filter id="sr"><feTurbulence baseFrequency=".03 .11" numOctaves="3" seed="8"/><feDisplacementMap in="SourceGraphic" scale="80"/></filter><g filter="url(#sr)">{sl}</g></svg><div class="a n" style="left:60px;top:250px;font:92px/1 Marker">Night one is</div>'
             f'<div class="a n" style="left:0;right:0;top:590px;text-align:center;font:440px/1 Protest;transform:rotate(-7deg);text-shadow:13px 13px 0 {PAPER}">Rock</div><div class="a" style="left:60px;right:60px;top:1330px;font:62px/1.24 Marker">Wear black.<br>Send us your walk-out song.</div><div class="a" style="left:60px;top:1534px;{F(48)}">Tomorrow, 5:30 PM, {T["venue"]}</div>')


if __name__ == "__main__":
    open(os.path.join(c.SP, "headliners-stories.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{I.L.k.CSS}</style>" + "".join(f() for f in (teaser, announce, howto, reveal)) + b.FIT)
    print("stories written, pool", pool)
