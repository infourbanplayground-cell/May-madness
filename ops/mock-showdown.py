# -*- coding: utf-8 -*-
"""SHOWDOWN (Vol.11 proposal, Jan 2027) — three mockups: the launch poster,
a fighter card and a VS screen, 1080x1920, with real players' cut-outs.

A 90s-arcade fighting-game world, original (no existing game's names, marks
or characters): neon yellow / cyan / red on a near-black violet night, a
chrome italic wordmark, scanlines, HUD bars. Figures on the cards are a
MOCKUP — the real stats would be derived from each player's record.

  python3.13 ops/mock-showdown.py && node ops/render-mock-showdown.mjs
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
CUT = os.path.join(SP, "showdown", "cut")
PORT = os.path.join(SP, "portraits")
OUT = os.path.join(SP, "showdown")


def cut(pid, keep=0.84):
    """A cut-out with the portrait's painted name banner cropped off and the foot faded."""
    im = Image.open(os.path.join(CUT, pid + ".png")).convert("RGBA")
    w, h = im.size
    im = im.crop((0, 0, w, int(h * keep)))
    a = im.getchannel("A")
    hh = im.size[1]
    fade = Image.linear_gradient("L").resize((w, int(hh * 0.22)))
    mask = Image.new("L", (w, hh), 255)
    mask.paste(Image.eval(fade, lambda v: 255 - v), (0, hh - fade.size[1]))
    im.putalpha(Image.composite(a, Image.new("L", (w, hh), 0), mask))
    b = io.BytesIO()
    im.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def tile(pid):
    im = Image.open(os.path.join(PORT, pid + ".jpg")).convert("RGB")
    w, h = im.size
    im = im.crop((0, 0, w, int(h * 0.72))).resize((240, int(240 * 0.72 * h / w)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


R = json.load(open(os.path.join(OUT, "roster.json")))
NAME = dict(R)
AAMIR, HAMED, OMER, QUSAI, HASSAN = ("p_mqf8rb1i_seau4", "p_mptqpbkf_ixqzu", "p_mptqpbkf_elgnc",
                                     "p_mvpa1bm9_klp6c", "p_mptqpbkf_p7qv5")
GRID = [pid for pid, _ in R if os.path.exists(os.path.join(PORT, pid + ".jpg"))][:15]
first = lambda pid: NAME.get(pid, "Hassan Salhi").split(" ")[0].upper()

CSS = bundle() + """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#000}
.board{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'JetBrains Mono',monospace;color:#fff;
  background:radial-gradient(120% 60% at 50% 38%,#3a1466 0%,#170a33 45%,#07040f 100%)}
.scan{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.22) 0 2px,transparent 2px 5px);pointer-events:none;z-index:50}
.vig{position:absolute;inset:0;background:radial-gradient(90% 70% at 50% 50%,transparent 55%,rgba(0,0,0,.75));z-index:49;pointer-events:none}
.grid{position:absolute;left:-20%;right:-20%;bottom:0;height:46%;z-index:1;
  background:linear-gradient(transparent 0,#0a0418 92%),
  repeating-linear-gradient(90deg,rgba(0,229,255,.55) 0 2px,transparent 2px 120px),
  repeating-linear-gradient(0deg,rgba(255,42,109,.55) 0 2px,transparent 2px 70px);
  transform:perspective(520px) rotateX(62deg);transform-origin:50% 100%}
.sun{position:absolute;left:50%;top:560px;width:760px;height:760px;margin-left:-380px;border-radius:50%;z-index:0;
  background:linear-gradient(#FFE500 0%,#FF8A00 45%,#FF2A6D 80%);
  -webkit-mask:repeating-linear-gradient(0deg,#000 0 26px,transparent 26px 36px);filter:drop-shadow(0 0 60px rgba(255,42,109,.6))}
.mtn{position:absolute;left:0;right:0;z-index:2;height:300px;
  background:#0b0620;clip-path:polygon(0 100%,0 55%,8% 40%,15% 52%,24% 22%,33% 46%,41% 30%,50% 8%,58% 34%,66% 20%,75% 44%,83% 26%,92% 48%,100% 36%,100% 100%)}
.logo{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;text-transform:uppercase;
  line-height:.86;letter-spacing:-.02em;
  background:linear-gradient(180deg,#fff 0%,#dff8ff 38%,#4fd8ff 49%,#0a2a6b 51%,#3ec6ff 70%,#fff 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
  -webkit-text-stroke:3px #0b0620;filter:drop-shadow(0 8px 0 #FF2A6D) drop-shadow(0 18px 30px rgba(0,229,255,.45))}
.y{color:#FFE500}.c{color:#00E5FF}.r{color:#FF2A6D}
.hud{font-family:'JetBrains Mono',monospace;font-weight:700;letter-spacing:.18em;text-transform:uppercase}
.blink{animation:none}
.tag{position:absolute;right:36px;top:36px;z-index:60;font-size:22px;letter-spacing:.2em;color:rgba(255,255,255,.55)}
.disp{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;text-transform:uppercase;line-height:.9}
"""


def poster():
    tiles = "".join(f'<div class="t" data-sel="{1 if k == 7 else 0}"><img src="{tile(p)}"><b>{first(p)}</b></div>'
                    for k, p in enumerate(GRID))
    return f"""
<div class="board" id="poster">
  <div class="sun"></div><div class="mtn" style="top:900px"></div><div class="grid"></div>
  <div class="hud y" style="position:absolute;top:130px;left:0;right:0;text-align:center;font-size:30px;z-index:5">URBAN PLAYGROUND PRESENTS</div>
  <div class="logo" style="position:absolute;top:190px;left:0;right:0;text-align:center;font-size:250px;z-index:5">SHOW<br>DOWN</div>
  <div class="hud c" style="position:absolute;top:668px;left:0;right:0;text-align:center;z-index:5"><span style="display:inline-block;font-size:34px;padding:10px 26px;background:#07040f;border:2px solid #00E5FF">VOL.11 · MUSCAT · JAN 2027</span></div>
  <div class="sel" style="position:absolute;top:900px;left:60px;right:60px;z-index:6">
    <div class="hud" style="text-align:center;font-size:30px;color:#fff;margin-bottom:18px">— SELECT YOUR FIGHTER —</div>
    <div class="tiles">{tiles}</div>
  </div>
  <div class="hud y" style="position:absolute;bottom:250px;left:0;right:0;text-align:center;font-size:56px;z-index:6;text-shadow:0 0 18px rgba(255,229,0,.8)">INSERT COIN</div>
  <div class="hud" style="position:absolute;bottom:190px;left:0;right:0;text-align:center;font-size:30px;z-index:6">ROUND 1 · MON 4 JAN · 5:30 PM</div>
  <div class="hud" style="position:absolute;bottom:130px;left:0;right:0;text-align:center;font-size:24px;color:rgba(255,255,255,.7);z-index:6">10 NIGHTS · 1 CHAMPION · BRING A PARTNER</div>
  <div class="vig"></div><div class="scan"></div><div class="tag hud">MOCKUP</div>
</div>"""


def card():
    stats = [("POWER", 86, "#FF2A6D"), ("DEFENCE", 74, "#00E5FF"), ("CLUTCH", 92, "#FFE500"), ("STAMINA", 81, "#7CFF6B")]
    bars = "".join(f'<div class="st"><span>{n}</span><i><u style="width:{v}%;background:{c}"></u></i><b>{v}</b></div>' for n, v, c in stats)
    return f"""
<div class="board" id="card">
  <div class="sun" style="top:330px;opacity:.9"></div><div class="mtn" style="top:760px"></div><div class="grid" style="height:40%"></div>
  <div class="hud c" style="position:absolute;top:110px;left:70px;font-size:28px;z-index:5">PLAYER 1 · FIGHTER 07</div>
  <div class="disp" style="position:absolute;top:150px;left:60px;font-size:200px;z-index:3;color:transparent;-webkit-text-stroke:3px rgba(0,229,255,.55)">AAMIR</div>
  <img src="{cut(AAMIR)}" style="position:absolute;left:50%;top:260px;width:900px;margin-left:-450px;z-index:4;filter:drop-shadow(0 0 30px rgba(255,42,109,.55))">
  <div class="plate" style="position:absolute;left:50px;right:50px;top:1260px;z-index:6">
    <div class="disp" style="font-size:118px;color:#fff;text-shadow:0 6px 0 #FF2A6D">AAMIR</div>
    <div class="hud y" style="font-size:34px;margin-top:10px">"THE CLOSER" · AL SAADI</div>
    <div class="row hud"><span>SPECIAL MOVE</span><b class="r">BANDEJA BREAKER</b></div>
    <div class="row hud"><span>HOME TURF</span><b>AL HAIL NORTH</b></div>
    <div class="stats">{bars}</div>
    <div class="row hud"><span>RIVAL</span><b class="c">HASSAN SALHI</b></div>
  </div>
  <div class="vig"></div><div class="scan"></div><div class="tag hud">MOCKUP · STATS ILLUSTRATIVE</div>
</div>"""


def vs():
    return f"""
<div class="board" id="vs" style="background:#07040f">
  <div class="half l"></div><div class="half rr"></div>
  <div class="hudbar" style="top:90px">
    <div class="hb"><div class="nm">OMER &amp; QUSAI</div><i><u style="width:100%"></u></i></div>
    <div class="clock disp">99</div>
    <div class="hb right"><div class="nm">AAMIR &amp; HAMED</div><i><u style="width:100%"></u></i></div>
  </div>
  <img src="{cut(OMER)}" class="f" style="left:-40px;top:420px;width:520px">
  <img src="{cut(QUSAI)}" class="f" style="left:110px;top:700px;width:450px">
  <img src="{cut(AAMIR)}" class="f flip" style="right:-40px;top:420px;width:520px">
  <img src="{cut(HAMED)}" class="f flip" style="right:110px;top:700px;width:450px">
  <div class="vsx disp">VS</div>
  <div class="hud" style="position:absolute;top:1560px;left:0;right:0;text-align:center;font-size:36px;z-index:20;color:#fff">THE FINAL · FIRST TO 9</div>
  <div class="disp" style="position:absolute;top:1610px;left:0;right:0;text-align:center;font-size:180px;z-index:20;color:#FFE500;
    text-shadow:0 8px 0 #FF2A6D,0 0 40px rgba(255,229,0,.6)">FIGHT!</div>
  <div class="vig"></div><div class="scan"></div><div class="tag hud">MOCKUP</div>
</div>"""


EXTRA = """
.tiles{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}
.t{position:relative;border:3px solid rgba(0,229,255,.5);background:#120826;aspect-ratio:1/1.05;overflow:hidden}
.t img{width:100%;height:100%;object-fit:cover;object-position:center 10%;filter:saturate(1.15)}
.t b{position:absolute;left:0;right:0;bottom:0;font-size:17px;letter-spacing:.08em;text-align:center;padding:4px 0;background:rgba(7,4,15,.82)}
.t[data-sel="1"]{border:5px solid #FFE500;box-shadow:0 0 0 4px #FF2A6D,0 0 40px rgba(255,229,0,.7);transform:scale(1.08);z-index:2}
.t[data-sel="1"]::after{content:"P1";position:absolute;top:4px;left:6px;font-weight:700;font-size:20px;color:#FFE500;text-shadow:0 2px 0 #000}
.plate{background:linear-gradient(180deg,rgba(11,6,32,.0),rgba(11,6,32,.92) 18%);padding:20px 10px 0}
.row{display:flex;justify-content:space-between;font-size:26px;padding:16px 0;border-top:2px solid rgba(0,229,255,.3);margin-top:10px}
.row span{color:rgba(255,255,255,.65)}
.stats{margin-top:12px}
.st{display:grid;grid-template-columns:200px 1fr 70px;align-items:center;gap:16px;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:26px;letter-spacing:.12em;padding:7px 0}
.st i{height:22px;background:#1b1036;border:2px solid rgba(255,255,255,.35);display:block;transform:skewX(-14deg)}
.st u{display:block;height:100%}
.st b{text-align:right}
#vs .half{position:absolute;top:0;bottom:0;width:62%;z-index:0}
#vs .half.l{left:-12%;background:linear-gradient(160deg,#00E5FF 0%,#1a2bff 45%,#0b0620 100%);clip-path:polygon(0 0,100% 0,62% 100%,0 100%)}
#vs .half.rr{right:-12%;background:linear-gradient(200deg,#FFE500 0%,#FF2A6D 45%,#2a0620 100%);clip-path:polygon(38% 0,100% 0,100% 100%,0 100%)}
#vs .f{position:absolute;z-index:5;filter:drop-shadow(0 0 24px rgba(0,0,0,.7))}
#vs .flip{transform:scaleX(-1)}
.vsx{position:absolute;left:0;right:0;top:1180px;text-align:center;font-size:330px;z-index:15;color:#fff;
  -webkit-text-stroke:6px #07040f;text-shadow:0 0 0 #000,10px 12px 0 #FF2A6D,-8px -6px 0 #00E5FF}
.hudbar{position:absolute;left:40px;right:40px;z-index:20;display:grid;grid-template-columns:1fr 140px 1fr;align-items:center;gap:14px}
.hb .nm{font-family:'JetBrains Mono',monospace;font-weight:700;font-size:28px;letter-spacing:.1em;margin-bottom:8px;text-shadow:0 2px 0 #000}
.hb.right{text-align:right}
.hb i{display:block;height:36px;border:3px solid #fff;background:#3a0a14;transform:skewX(-16deg)}
.hb.right i{transform:skewX(16deg)}
.hb u{display:block;height:100%;background:linear-gradient(#FFE500,#FF9A00)}
.clock{text-align:center;font-size:96px;color:#FFE500;text-shadow:0 5px 0 #FF2A6D}
"""

if __name__ == "__main__":
  html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}{EXTRA}</style></head><body>{poster()}{card()}{vs()}</body></html>"
  os.makedirs(OUT, exist_ok=True)
  open(os.path.join(OUT, "showdown-mock.html"), "w").write(html)
  print("wrote", os.path.join(OUT, "showdown-mock.html"))
