# -*- coding: utf-8 -*-
"""Vol.11 theme proposals beside SHOWDOWN: MUSCAT 2077 (cyberpunk), OUTLAWS
(desert western, bounties) and THE ARC (anime tournament). A launch poster
and a player card for each, 1080x1920, with real players' cut-outs.
MOCKUPS: the card figures are illustrative.

  python3.13 ops/mock-themes.py && node ops/render-mock-showdown.mjs   (IDS=... picks the boards)
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("sd", os.path.join(HERE, "ops", "mock-showdown.py"))
sd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sd)          # reuses cut(), tile(), the roster, the base CSS
cut, tile, CSS = sd.cut, sd.tile, sd.CSS
AAMIR, HAMED, OMER, QUSAI, HASSAN = sd.AAMIR, sd.HAMED, sd.OMER, sd.QUSAI, sd.HASSAN
GRID = sd.GRID


# ── MUSCAT 2077 ───────────────────────────────────────────────────────────
def cyber_poster():
    return f"""
<div class="board" id="cy-poster" style="background:linear-gradient(#020b12,#071a24 45%,#12051c)">
  <div class="rain"></div>
  <div class="sky"></div>
  <div class="neonsign" style="top:150px;left:70px">OPEN 24/7</div>
  <div class="neonsign m" style="top:230px;right:70px">PADEL · CLUB</div>
  <div class="glitch disp" style="position:absolute;top:360px;left:0;right:0;text-align:center;font-size:150px" data-t="MUSCAT">MUSCAT</div>
  <div class="glitch disp" style="position:absolute;top:540px;left:0;right:0;text-align:center;font-size:300px;color:#FF2BD6" data-t="2077">2077</div>
  <img src="{cut(OMER)}" style="position:absolute;left:50%;top:780px;width:760px;margin-left:-380px;z-index:5;filter:saturate(1.3) contrast(1.1) drop-shadow(-10px 0 0 rgba(0,240,255,.55)) drop-shadow(10px 0 0 rgba(255,43,214,.55))">
  <div class="cyhud" style="bottom:300px">VOL.11 // MUSCAT // JAN 2027</div>
  <div class="cyhud m" style="bottom:240px">BOOT SEQUENCE: MON 4 JAN · 17:30</div>
  <div class="cyhud" style="bottom:180px;opacity:.7">ONE IMPLANT EACH. USE IT WISELY.</div>
  <div class="vig"></div><div class="scan"></div><div class="tag hud">MOCKUP</div>
</div>"""


def cyber_card():
    return f"""
<div class="board" id="cy-card" style="background:linear-gradient(160deg,#021219,#0b0420)">
  <div class="rain" style="opacity:.5"></div>
  <div class="frame"></div>
  <div class="cyhud" style="top:110px;left:80px;right:auto">ID // UP-0007 · CLASS: CLOSER</div>
  <img src="{cut(AAMIR)}" style="position:absolute;left:50%;top:230px;width:820px;margin-left:-410px;z-index:5;filter:grayscale(.35) saturate(1.6) hue-rotate(-12deg) contrast(1.15) drop-shadow(0 0 28px rgba(0,240,255,.6))">
  <div class="holo"></div>
  <div class="cyplate">
    <div class="disp glitch" data-t="AAMIR" style="font-size:150px">AAMIR</div>
    <div class="cyrow"><span>IMPLANT</span><b style="color:#FF2BD6">OVERCLOCK // 2X ONE MATCH</b></div>
    <div class="cyrow"><span>STATUS</span><b style="color:#00F0FF">ARMED · 1 CHARGE</b></div>
    <div class="cyrow"><span>WINS // SEASON</span><b>14 — 3</b></div>
    <div class="cyrow"><span>THREAT LEVEL</span><b style="color:#FFE500">█████████░ 92%</b></div>
  </div>
  <div class="vig"></div><div class="scan"></div><div class="tag hud">MOCKUP · STATS ILLUSTRATIVE</div>
</div>"""


# ── OUTLAWS ───────────────────────────────────────────────────────────────
def west_poster():
    return f"""
<div class="board" id="ow-poster" style="background:linear-gradient(#2b0f06 0%,#8a2a0c 30%,#e2761f 58%,#f6c35a 72%,#5a2a12 73%,#2a1208 100%)">
  <div class="wsun"></div>
  <div class="dune" style="top:1330px;background:#3a170a"></div>
  <div class="dune d2" style="top:1420px;background:#241005"></div>
  <img src="{cut(HASSAN)}" style="position:absolute;left:-70px;top:840px;width:640px;z-index:4;filter:sepia(.55) contrast(1.15) brightness(.82) drop-shadow(0 0 0 #000)">
  <img src="{cut(AAMIR)}" class="flipx" style="position:absolute;right:-70px;top:840px;width:640px;z-index:4;filter:sepia(.55) contrast(1.15) brightness(.82)">
  <div class="hud" style="position:absolute;top:150px;left:0;right:0;text-align:center;font-size:28px;color:#f6dca0;z-index:6;letter-spacing:.4em">URBAN PLAYGROUND · VOL.11</div>
  <div class="disp" style="position:absolute;top:210px;left:0;right:0;text-align:center;font-size:135px;font-style:normal;z-index:6;color:#f3d9a4;
     letter-spacing:.02em;text-shadow:0 8px 0 #3a1306,0 0 50px rgba(0,0,0,.5)">OUTLAWS</div>
  <div class="hud" style="position:absolute;top:480px;left:0;right:0;text-align:center;font-size:34px;color:#2a1006;z-index:6">— OF THE WAHIBA —</div>
  <div class="ribbon" style="top:1600px">TEN NIGHTS · ONE TOWN · BOUNTIES ON THE TOP THREE</div>
  <div class="hud" style="position:absolute;bottom:170px;left:0;right:0;text-align:center;font-size:32px;color:#f3d9a4;z-index:7">RIDES IN MON 4 JAN · 5:30 PM</div>
  <div class="grain"></div><div class="vig"></div><div class="tag hud" style="color:rgba(255,240,200,.7)">MOCKUP</div>
</div>"""


def west_card():
    return f"""
<div class="board" id="ow-card" style="background:#2a1208">
  <div class="paper">
    <div class="disp" style="font-style:normal;font-size:150px;color:#2a1006;text-align:center;letter-spacing:.04em">WANTED</div>
    <div class="hud" style="text-align:center;font-size:34px;color:#5a2a12;margin-top:-6px">DEAD OR ALIVE · ON ANY COURT</div>
    <div class="pic"><img src="{cut(AAMIR)}"></div>
    <div class="disp" style="font-style:normal;font-size:120px;color:#2a1006;text-align:center;margin-top:24px">AAMIR AL SAADI</div>
    <div class="hud" style="text-align:center;font-size:32px;color:#5a2a12;margin-top:6px">ALIAS "THE CLOSER" · #1 ON THE TABLE</div>
    <div class="reward"><span class="hud">REWARD</span><b class="disp">+5 PTS</b><span class="hud">TO WHOEVER BEATS HIM</span></div>
  </div>
  <div class="grain"></div><div class="vig"></div><div class="tag hud" style="color:rgba(255,240,200,.7)">MOCKUP · BOUNTY ILLUSTRATIVE</div>
</div>"""


# ── THE ARC ───────────────────────────────────────────────────────────────
def arc_poster():
    return f"""
<div class="board" id="arc-poster" style="background:linear-gradient(#0d3cff,#38b6ff 55%,#ffd6f0)">
  <div class="speed"></div><div class="dots"></div>
  <img src="{cut(QUSAI)}" style="position:absolute;left:-60px;top:640px;width:620px;z-index:4;filter:saturate(1.5) contrast(1.25) drop-shadow(0 0 0 #fff) drop-shadow(6px 0 0 #fff) drop-shadow(-6px 0 0 #fff) drop-shadow(0 6px 0 #fff)">
  <img src="{cut(OMER)}" class="flipx" style="position:absolute;right:-60px;top:560px;width:680px;z-index:5;filter:saturate(1.5) contrast(1.25) drop-shadow(6px 0 0 #fff) drop-shadow(-6px 0 0 #fff) drop-shadow(0 6px 0 #fff)">
  <div class="arcbar" style="top:150px">TOURNAMENT ARC · VOL.11</div>
  <div class="disp arclogo" style="position:absolute;top:220px;left:0;right:0;text-align:center;font-size:300px">THE<br>ARC</div>
  <div class="arcbox" style="bottom:300px">EPISODE 1 · <b>THE TOURNAMENT BEGINS</b></div>
  <div class="hud" style="position:absolute;bottom:220px;left:0;right:0;text-align:center;font-size:34px;color:#0b1240;z-index:7">MON 4 JAN · 5:30 PM · MUSCAT</div>
  <div class="tag hud" style="color:#0b1240">MOCKUP</div>
</div>"""


def arc_card():
    return f"""
<div class="board" id="arc-card" style="background:#fff">
  <div class="speed dark"></div>
  <div class="disp" style="position:absolute;top:130px;left:50px;font-size:160px;color:#ff2a6d;z-index:3;transform:rotate(-6deg);text-shadow:8px 8px 0 #0b1240">AAMIR!!</div>
  <img src="{cut(AAMIR)}" style="position:absolute;left:50%;top:300px;width:860px;margin-left:-430px;z-index:4;filter:saturate(1.6) contrast(1.3) drop-shadow(8px 0 0 #0b1240) drop-shadow(-8px 0 0 #0b1240) drop-shadow(0 8px 0 #0b1240)">
  <div class="arcplate">
    <div class="disp" style="font-size:104px;color:#0b1240">AAMIR AL SAADI</div>
    <div class="arcrow"><span>TITLE</span><b>THE QUIET CLOSER</b></div>
    <div class="arcrow"><span>ULTIMATE</span><b style="color:#ff2a6d">BANDEJA STORM</b></div>
    <div class="arcrow"><span>POWER LEVEL</span><b>9,200</b></div>
    <div class="arcrow"><span>RIVAL</span><b style="color:#0d3cff">HASSAN SALHI</b></div>
  </div>
  <div class="tag hud" style="color:#0b1240">MOCKUP · STATS ILLUSTRATIVE</div>
</div>"""


EXTRA = sd.EXTRA + """
.flipx{transform:scaleX(-1)}
/* 2077 */
.rain{position:absolute;inset:0;z-index:1;background:repeating-linear-gradient(105deg,rgba(0,240,255,.10) 0 2px,transparent 2px 23px);opacity:.8}
.sky{position:absolute;left:0;right:0;top:1020px;height:520px;z-index:2;background:#03070d;
  clip-path:polygon(0 100%,0 40%,6% 40%,6% 22%,12% 22%,12% 48%,18% 48%,18% 10%,22% 10%,22% 0,26% 0,26% 34%,33% 34%,33% 18%,40% 18%,40% 52%,46% 52%,46% 26%,54% 26%,54% 6%,58% 6%,58% 44%,65% 44%,65% 14%,72% 14%,72% 38%,79% 38%,79% 20%,86% 20%,86% 50%,93% 50%,93% 30%,100% 30%,100% 100%);
  box-shadow:0 -2px 0 #00F0FF}
.neonsign{position:absolute;z-index:6;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:40px;letter-spacing:.2em;color:#00F0FF;
  padding:10px 18px;border:3px solid #00F0FF;box-shadow:0 0 22px rgba(0,240,255,.8),inset 0 0 18px rgba(0,240,255,.5);text-shadow:0 0 12px #00F0FF}
.neonsign.m{color:#FF2BD6;border-color:#FF2BD6;box-shadow:0 0 22px rgba(255,43,214,.8),inset 0 0 18px rgba(255,43,214,.5);text-shadow:0 0 12px #FF2BD6}
.glitch{z-index:6;color:#eafcff;text-shadow:-6px 0 0 rgba(0,240,255,.9),6px 0 0 rgba(255,43,214,.9),0 0 40px rgba(0,240,255,.4)}
.cyhud{position:absolute;left:80px;right:80px;z-index:7;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.18em;color:#00F0FF;text-align:center}
.cyhud.m{color:#FF2BD6}
.frame{position:absolute;inset:60px;border:2px solid rgba(0,240,255,.6);z-index:3;clip-path:polygon(0 0,40% 0,44% 3%,100% 3%,100% 100%,60% 100%,56% 97%,0 97%)}
.holo{position:absolute;left:0;right:0;top:230px;height:1000px;z-index:6;background:repeating-linear-gradient(0deg,rgba(0,240,255,.12) 0 2px,transparent 2px 7px);mix-blend-mode:screen}
.cyplate{position:absolute;left:90px;right:90px;top:1190px;z-index:8;background:rgba(2,10,16,.82);border:2px solid #00F0FF;padding:20px 30px 16px;
  box-shadow:0 0 30px rgba(0,240,255,.35)}
.cyrow{display:flex;justify-content:space-between;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:26px;letter-spacing:.12em;padding:14px 0;border-top:1px solid rgba(0,240,255,.35)}
.cyrow span{color:rgba(234,252,255,.6)}
/* OUTLAWS */
.wsun{position:absolute;left:50%;top:760px;width:720px;height:720px;margin-left:-360px;border-radius:50%;background:radial-gradient(#fff3c4,#f6b53c 60%,rgba(246,181,60,0) 72%);z-index:1}
.dune{position:absolute;left:-10%;right:-10%;height:700px;z-index:3;border-radius:50% 50% 0 0/22% 30% 0 0}
.dune.d2{border-radius:40% 60% 0 0/30% 18% 0 0;z-index:5}
.ribbon{position:absolute;left:60px;right:60px;z-index:7;background:#f3d9a4;color:#2a1006;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:28px;letter-spacing:.12em;text-align:center;padding:18px 10px;
  box-shadow:0 8px 0 #3a1306}
.grain{position:absolute;inset:0;z-index:40;pointer-events:none;opacity:.25;background:repeating-radial-gradient(circle at 30% 40%,rgba(0,0,0,.35) 0 1px,transparent 1px 3px)}
.paper{position:absolute;left:70px;right:70px;top:110px;bottom:110px;z-index:5;padding:60px 50px;
  background:radial-gradient(120% 90% at 50% 40%,#f1dcae,#dcb878 70%,#b78a49);box-shadow:0 30px 60px rgba(0,0,0,.6);transform:rotate(-1.2deg);
  clip-path:polygon(0 1%,4% 0,30% 1%,60% 0,96% 1%,100% 3%,99% 40%,100% 70%,99% 98%,94% 100%,50% 99%,8% 100%,0 98%,1% 60%)}
.pic{margin:34px auto 0;width:640px;height:760px;border:10px solid #2a1006;overflow:hidden;background:#c89a5a}
.pic img{width:100%;height:100%;object-fit:cover;object-position:center 0;filter:sepia(.85) contrast(1.25) brightness(.9)}
.reward{margin-top:30px;display:flex;flex-direction:column;align-items:center;gap:4px;color:#2a1006}
.reward .hud{font-size:30px}
.reward b{font-size:150px;font-style:normal;color:#8a1c0c}
/* THE ARC */
.speed{position:absolute;inset:-20%;z-index:1;background:repeating-conic-gradient(from 0deg at 50% 45%,rgba(255,255,255,.55) 0 1.4deg,transparent 1.4deg 6deg);opacity:.6}
.speed.dark{background:repeating-conic-gradient(from 0deg at 50% 40%,rgba(11,18,64,.16) 0 1.2deg,transparent 1.2deg 5deg);opacity:1}
.dots{position:absolute;inset:0;z-index:2;background:radial-gradient(rgba(255,255,255,.5) 2px,transparent 2.5px) 0 0/16px 16px;
  -webkit-mask:linear-gradient(transparent 40%,#000 100%)}
.arclogo{z-index:6;font-style:italic;color:#fff;-webkit-text-stroke:8px #0b1240;paint-order:stroke fill;text-shadow:12px 12px 0 #ff2a6d;line-height:.82}
.arcbar{position:absolute;left:0;right:0;z-index:7;text-align:center;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.3em;color:#fff;text-shadow:0 3px 0 #0b1240}
.arcbox{position:absolute;left:60px;right:60px;z-index:7;background:#fff;color:#0b1240;border:6px solid #0b1240;box-shadow:12px 12px 0 #ff2a6d;
  font-family:'JetBrains Mono',monospace;font-weight:700;font-size:32px;letter-spacing:.06em;text-align:center;padding:22px 10px}
.arcplate{position:absolute;left:60px;right:60px;top:1250px;z-index:7;background:#fff;border:6px solid #0b1240;box-shadow:14px 14px 0 #ff2a6d;padding:22px 34px 14px}
.arcrow{display:flex;justify-content:space-between;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:28px;letter-spacing:.1em;padding:14px 0;border-top:3px solid #0b1240;color:#0b1240}
"""

html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}{EXTRA}</style></head><body>"
        + cyber_poster() + cyber_card() + west_poster() + west_card() + arc_poster() + arc_card() + "</body></html>")
open(os.path.join(sd.OUT, "showdown-mock.html"), "w").write(html)
print("wrote", os.path.join(sd.OUT, "showdown-mock.html"))
