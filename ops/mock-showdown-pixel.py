# -*- coding: utf-8 -*-
"""SHOWDOWN in the owner's PIXEL-ART direction (8 Dec 2026: two 16-bit K.O.
screens of Majdi). Six story boards, 1080x1920: the K.O. post, the VS screen,
character select, the fighter card, high scores and CONTINUE?.

Type is Press Start 2P (vendored, OFL). Players without pixel art yet are
their Heist portraits PIXELATED here (box-downscale, 28-colour palette,
nearest-neighbour up) — a stand-in for the pixel portraits the owner would
generate. Every figure is ILLUSTRATIVE.

  python3.13 ops/mock-showdown-pixel.py && \
  OUT=brand/themes-vol11/pixel IDS=px-ko,px-vs,px-select,px-card,px-scores,px-continue node ops/render-mock-showdown.mjs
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

A = os.path.join(HERE, "brand", "themes-vol11", "art")
F = os.path.join(HERE, "brand", "themes-vol11", "fonts")
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
R = {n: p for p, n in json.load(open(os.path.join(SP, "showdown", "roster.json")))}


def enc(im, fmt="JPEG"):
    b = io.BytesIO()
    im.save(b, fmt, **({"quality": 92} if fmt == "JPEG" else {}))
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()


def art(name, box=None, w=None):
    im = Image.open(os.path.join(A, name)).convert("RGB")
    if box:
        im = im.crop(box)
    if w:
        im = im.resize((w, int(im.size[1] * w / im.size[0])), Image.LANCZOS)
    return enc(im)


def px(name, cells=46, out=368):
    """A Heist portrait turned into a chunky pixel portrait."""
    im = Image.open(os.path.join(SP, "portraits", R[name] + ".jpg")).convert("RGB")
    w, h = im.size
    im = im.crop((int(w * .08), 0, int(w * .92), int(h * .70)))
    ch = int(cells * im.size[1] / im.size[0])
    small = im.resize((cells, ch), Image.BOX).quantize(28, method=Image.Quantize.MEDIANCUT).convert("RGB")
    return enc(small.resize((out, int(out * ch / cells)), Image.NEAREST), "PNG")


def ff(fam, file):
    d = base64.b64encode(open(os.path.join(F, file), "rb").read()).decode()
    return f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{d}) format('woff2')}}"


KO = art("px-ko-2.jpg")
MAJDI_FULL = art("px-ko-1.jpg", box=(430, 110, 990, 900))     # Majdi alone, nothing else from that frame
STAGE_TOP = art("px-ko-2.jpg", box=(700, 0, 1672, 760), w=1080)
LOGO = art("showdown-logo-cut.png") if False else None

CSS = bundle() + ff("P2P", "PressStart2P-latin.woff2") + """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#000}
.board{position:relative;width:1080px;height:1920px;overflow:hidden;color:#fff;font-family:'P2P',monospace;image-rendering:pixelated;
  background:#120a2e}
.p{font-family:'P2P',monospace;line-height:1.35}
.abs{position:absolute}
.tag{position:absolute;right:26px;top:22px;z-index:90;font:16px 'P2P',monospace;color:rgba(255,255,255,.5)}
.scan{position:absolute;inset:0;z-index:80;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(0,0,0,.22) 0 3px,transparent 3px 6px)}
.stars{position:absolute;inset:0;z-index:0;background:
  radial-gradient(#fff 2px,transparent 2.5px) 0 0/97px 83px,radial-gradient(#ffd400 2px,transparent 2.5px) 40px 30px/131px 149px,
  radial-gradient(#35d7ff 2px,transparent 2.5px) 70px 60px/173px 113px,linear-gradient(#0b0626,#2a0d5c 60%,#4a0f4f)}
.y{color:#FFD400}.r{color:#FF3B2F}.c{color:#35D7FF}.g{color:#7DFF5A}
.box{position:absolute;z-index:10;background:#0b0626;border:6px solid #fff;box-shadow:0 0 0 6px #2a1a6e,8px 8px 0 6px #000}
.title{position:absolute;left:0;right:0;text-align:center;z-index:20;color:#FFD400;
  text-shadow:6px 6px 0 #FF3B2F,12px 12px 0 #000}
.sd{position:absolute;left:0;right:0;text-align:center;z-index:20;font-size:84px;letter-spacing:4px;
  background:linear-gradient(#fff 0 40%,#9fe6ff 40% 55%,#FFD400 55% 80%,#ff8a00 80%);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(6px 6px 0 #FF3B2F) drop-shadow(6px 6px 0 #000)}
.bar{height:44px;border:6px solid #fff;background:#5b0d10;box-shadow:6px 6px 0 #000}
.bar u{display:block;height:100%;background:linear-gradient(#ffe866 0 50%,#ffc400 50%)}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.cell{position:relative;border:6px solid #35D7FF;background:#000;aspect-ratio:1/1.1;overflow:hidden;box-shadow:6px 6px 0 #000}
.cell img{width:100%;height:100%;object-fit:cover;object-position:center 0}
.cell b{position:absolute;left:0;right:0;bottom:0;font:16px 'P2P',monospace;text-align:center;padding:8px 0;background:rgba(0,0,0,.8)}
.cell[data-k="1"]{border-color:#FFD400;outline:6px solid #FF3B2F}
.cell[data-k="2"]{border-color:#FF3B2F;outline:6px solid #35D7FF}
.cell[data-k]::after{position:absolute;top:8px;left:8px;font:22px 'P2P',monospace;text-shadow:3px 3px 0 #000}
.cell[data-k="1"]::after{content:"1P";color:#FFD400}.cell[data-k="2"]::after{content:"2P";color:#FF3B2F}
.hs{display:grid;grid-template-columns:150px 1fr 180px;gap:10px;font:30px 'P2P',monospace;padding:20px 40px}
.st{display:grid;grid-template-columns:240px 1fr;align-items:center;gap:20px;font:24px 'P2P',monospace;padding:10px 0}
.st i{display:block;height:30px;border:4px solid #fff;background:#1a0f3c}
.st u{display:block;height:100%}
"""


def ko():
    return f"""
<div class="board" id="px-ko">
  <div class="stars"></div>
  <div class="sd" style="top:130px">SHOWDOWN</div>
  <div class="p c" style="position:absolute;top:250px;left:0;right:0;text-align:center;font-size:24px;z-index:20">VOL.11 · ROUND 2 · GROUP E</div>
  <div class="box" style="left:30px;right:30px;top:340px;height:620px;padding:0;overflow:hidden"><img src="{KO}" style="width:100%;height:100%;object-fit:cover"></div>
  <div class="title p" style="top:1040px;font-size:190px">K.O.!</div>
  <div class="p" style="position:absolute;top:1300px;left:0;right:0;text-align:center;font-size:52px;z-index:20;text-shadow:5px 5px 0 #FF3B2F">MAJDI &amp; NAWAF</div>
  <div class="p" style="position:absolute;top:1400px;left:0;right:0;text-align:center;font-size:30px;z-index:20">BEAT MUTAZ &amp; BASIL</div>
  <div class="p y" style="position:absolute;top:1470px;left:0;right:0;text-align:center;font-size:110px;z-index:20;text-shadow:6px 6px 0 #000">6-2</div>
  <div class="p g" style="position:absolute;top:1640px;left:0;right:0;text-align:center;font-size:28px;z-index:20">COMBO x3 · +3 PTS</div>
  <div class="scan"></div><div class="tag">MOCKUP · RESULT ILLUSTRATIVE</div>
</div>"""


def vs():
    return f"""
<div class="board" id="px-vs">
  <div class="abs" style="inset:0;background:linear-gradient(160deg,#1d4dff 0 50%,#ff2a4a 50%)"></div>
  <div class="scan" style="z-index:1;opacity:.5"></div>
  <div class="abs" style="left:40px;right:40px;top:70px;z-index:20;display:grid;grid-template-columns:1fr 150px 1fr;gap:16px;align-items:center">
    <div><div class="p y" style="font-size:26px;margin-bottom:10px">1P MAJDI</div><div class="bar"><u style="width:100%"></u></div></div>
    <div class="p y" style="font-size:64px;text-align:center;text-shadow:5px 5px 0 #FF3B2F">99</div>
    <div style="text-align:right"><div class="p r" style="font-size:26px;margin-bottom:10px">2P AAMIR</div><div class="bar" style="transform:scaleX(-1)"><u style="width:100%"></u></div></div>
  </div>
  <div class="box" style="left:60px;top:260px;width:560px;height:640px;padding:0;overflow:hidden;border-color:#FFD400"><img src="{px('Majdi', 52, 560)}" style="width:100%;height:100%;object-fit:cover;object-position:center 0"></div>
  <div class="p" style="position:absolute;left:60px;top:930px;font-size:44px;z-index:20;text-shadow:5px 5px 0 #000">MAJDI</div>
  <div class="box" style="right:60px;top:1000px;width:560px;height:640px;padding:0;overflow:hidden;border-color:#FF3B2F"><img src="{px('Aamir Al Saadi', 52, 560)}" style="width:100%;height:100%;object-fit:cover;object-position:center 0"></div>
  <div class="p" style="position:absolute;right:60px;top:1670px;font-size:44px;z-index:20;text-shadow:5px 5px 0 #000">AAMIR</div>
  <div class="title p" style="top:820px;left:520px;right:auto;font-size:170px">VS</div>
  <div class="scan"></div><div class="tag">MOCKUP · PIXELATED STAND-INS</div>
</div>"""


def select():
    names = ["Majdi", "Nawaf Wahaibi", "Aamir Al Saadi", "Hamed Amri", "Hassan Salhi", "Qusai", "Omer Al Rusheidi", "Talal Hasni",
             "Jamal Hasni", "amjad", "A10", "Sulieman", "Basil", "Anas", "Laith", "Ali"]
    cells = "".join(f'<div class="cell"{" data-k=\"1\"" if n == "Majdi" else (" data-k=\"2\"" if n == "Nawaf Wahaibi" else "")}>'
                    f'<img src="{px(n, 38, 240)}"><b>{n.split(" ")[0].upper()}</b></div>' for n in names)
    return f"""
<div class="board" id="px-select">
  <div class="stars"></div>
  <div class="sd" style="top:110px;font-size:72px">SHOWDOWN</div>
  <div class="title p" style="top:250px;font-size:46px">SELECT YOUR</div>
  <div class="title p" style="top:320px;font-size:62px">FIGHTER</div>
  <div class="abs" style="left:56px;right:56px;top:450px;z-index:10"><div class="grid">{cells}</div></div>
  <div class="p" style="position:absolute;top:1620px;left:0;right:0;text-align:center;font-size:30px;z-index:20"><span class="y">1P MAJDI</span> + <span class="c">2P NAWAF</span></div>
  <div class="p r" style="position:absolute;top:1700px;left:0;right:0;text-align:center;font-size:26px;z-index:20">PRESS START TO CHECK IN</div>
  <div class="scan"></div><div class="tag">MOCKUP · PIXELATED STAND-INS</div>
</div>"""


def card():
    stats = [("POWER", 84, "#FF3B2F"), ("SPEED", 90, "#35D7FF"), ("CLUTCH", 78, "#FFD400"), ("DEFENCE", 72, "#7DFF5A")]
    bars = "".join(f'<div class="st"><span>{n}</span><i><u style="width:{v}%;background:{c}"></u></i></div>' for n, v, c in stats)
    return f"""
<div class="board" id="px-card">
  <div class="stars"></div>
  <div class="p y" style="position:absolute;top:90px;left:60px;font-size:26px;z-index:20">FIGHTER 12</div>
  <div class="p c" style="position:absolute;top:90px;right:60px;font-size:26px;z-index:20">GROUP E</div>
  <div class="box" style="left:60px;right:60px;top:150px;height:1000px;padding:0;overflow:hidden;border-color:#FFD400">
    <img src="{MAJDI_FULL}" style="width:100%;height:100%;object-fit:cover;object-position:center 20%"></div>
  <div class="title p" style="top:1200px;font-size:100px;color:#fff">MAJDI</div>
  <div class="p y" style="position:absolute;top:1340px;left:0;right:0;text-align:center;font-size:26px;z-index:20">"THE WALL" · NO 12</div>
  <div class="abs" style="left:80px;right:80px;top:1410px;z-index:20">
    <div class="p" style="font-size:24px;display:flex;justify-content:space-between;padding:10px 0"><span>SPECIAL</span><span class="r">GLASS CANNON</span></div>
    {bars}
    <div class="p" style="font-size:24px;display:flex;justify-content:space-between;padding:14px 0 0"><span>RIVAL</span><span class="c">AAMIR</span></div>
  </div>
  <div class="scan"></div><div class="tag">MOCKUP · STATS ILLUSTRATIVE</div>
</div>"""


def scores():
    rows = [("1ST", "AAMIR", 52, "#FFD400"), ("2ND", "HASSAN", 48, "#d9e4ff"), ("3RD", "QUSAI", 40, "#ff9a4d"), ("4TH", "HAMED", 34, "#7DFF5A"),
            ("5TH", "OMER", 30, "#35D7FF"), ("6TH", "AMJAD", 28, "#FF3B2F"), ("7TH", "A10", 28, "#ff66d4"), ("8TH", "TALAL", 26, "#FFD400"),
            ("9TH", "NAWAF", 24, "#d9e4ff"), ("10TH", "MAJDI", 24, "#7DFF5A")]
    body = "".join(f'<div class="hs" style="color:{c}"><span>{r}</span><span>{n}</span><span style="text-align:right">{p:05d}</span></div>' for r, n, p, c in rows)
    return f"""
<div class="board" id="px-scores" style="background:#000">
  <div class="sd" style="top:120px;font-size:72px">SHOWDOWN</div>
  <div class="title p" style="top:290px;font-size:56px">HIGH SCORES</div>
  <div class="p c" style="position:absolute;top:420px;left:40px;right:40px;display:grid;grid-template-columns:150px 1fr 180px;gap:10px;padding:0 40px;font-size:24px;z-index:20">
    <span>RANK</span><span>NAME</span><span style="text-align:right">SCORE</span></div>
  <div class="abs" style="left:0;right:0;top:480px;z-index:20">{body}</div>
  <div class="p" style="position:absolute;top:1500px;left:0;right:0;text-align:center;font-size:26px;z-index:20">AFTER ROUND 2 OF 10</div>
  <div class="p y" style="position:absolute;top:1580px;left:0;right:0;text-align:center;font-size:26px;z-index:20">BEAT YOUR RIVAL +3</div>
  <div class="scan"></div><div class="tag">MOCKUP · FIGURES ILLUSTRATIVE</div>
</div>"""


def cont():
    return f"""
<div class="board" id="px-continue">
  <img src="{STAGE_TOP}" class="abs" style="left:0;top:0;width:1080px;height:1920px;object-fit:cover;filter:brightness(.55)">
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(10,4,30,.3),rgba(10,4,30,.92) 55%)"></div>
  <div class="sd" style="top:150px">SHOWDOWN</div>
  <div class="title p" style="top:700px;font-size:90px;color:#fff">CONTINUE?</div>
  <div class="title p" style="top:860px;font-size:300px">9</div>
  <div class="p" style="position:absolute;top:1250px;left:0;right:0;text-align:center;font-size:40px;z-index:20">ROUND 3</div>
  <div class="p y" style="position:absolute;top:1330px;left:0;right:0;text-align:center;font-size:44px;z-index:20">MON 11 JAN</div>
  <div class="p c" style="position:absolute;top:1410px;left:0;right:0;text-align:center;font-size:32px;z-index:20">5:30 PM</div>
  <div class="p r" style="position:absolute;top:1560px;left:0;right:0;text-align:center;font-size:30px;z-index:20">INSERT COIN · 7 OMR</div>
  <div class="p" style="position:absolute;top:1640px;left:0;right:0;text-align:center;font-size:24px;z-index:20">BRING A PARTNER</div>
  <div class="scan"></div><div class="tag">MOCKUP</div>
</div>"""


if __name__ == "__main__":
    html = ("<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>"
            + ko() + vs() + select() + card() + scores() + cont() + "</body></html>")
    open(os.path.join(SP, "showdown", "showdown-mock.html"), "w").write(html)
    print("wrote")
