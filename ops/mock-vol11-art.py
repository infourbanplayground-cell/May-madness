# -*- coding: utf-8 -*-
"""Vol.11 pitch, built on the OWNER'S OWN generated art (8 Dec 2026):
SHOWDOWN (arcade fighter) and OUTLAWS (desert western), three boards each,
1080x1920 — the launch poster, the player card, the signature screen.

Art in brand/themes-vol11/art/ (keyed logos, cut-out fighters); the western
faces Rye + Smokum vendored in brand/themes-vol11/fonts/. Figures on the
cards (stats, bounties) are ILLUSTRATIVE — the real ones would be derived.

  python3.13 ops/mock-vol11-art.py && \
  OUT=brand/themes-vol11/pitch IDS=sd-poster,sd-card,sd-vs,ow-poster,ow-wanted,ow-board node ops/render-mock-showdown.mjs
"""
import base64
import io
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

A = os.path.join(HERE, "brand", "themes-vol11", "art")
F = os.path.join(HERE, "brand", "themes-vol11", "fonts")
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
OUT = os.path.join(SP, "showdown")


def img(name, maxw=None, q=88):
    im = Image.open(os.path.join(A, name))
    if maxw and im.size[0] > maxw:
        im = im.resize((maxw, int(im.size[1] * maxw / im.size[0])), Image.LANCZOS)
    b = io.BytesIO()
    if im.mode == "RGBA":
        im.save(b, "PNG")
        return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
    im.convert("RGB").save(b, "JPEG", quality=q)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def portrait(pid, sepia=True):
    im = Image.open(os.path.join(SP, "portraits", pid + ".jpg")).convert("RGB")
    w, h = im.size
    im = im.crop((0, 0, w, int(h * 0.78))).resize((520, int(520 * 0.78 * h / w)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def ff(fam, file):
    d = base64.b64encode(open(os.path.join(F, file), "rb").read()).decode()
    return f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{d}) format('woff2')}}"


STAGE, SDLOGO = img("showdown-stage.jpg", 1672), img("showdown-logo-cut.png", 1400)
DUO, HAMED, AAMIR = img("fighters-duo.png", 1122), img("fighter-hamed.png"), img("fighter-aamir.png")
WEST, OWLOGO = img("outlaws-keyart.jpg", 941, 92), img("outlaws-logo-cut.png", 1400)
PAPER, OUTLAW = img("wanted-paper.jpg", 941, 90), img("outlaw-aamir.jpg", 1122, 90)
HASSAN, QUSAI = portrait("p_mptqpbkf_p7qv5"), portrait("p_mvpa1bm9_klp6c")

CSS = bundle() + ff("Rye", "Rye-latin.woff2") + ff("Smokum", "Smokum-latin.woff2") + """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#000}
.board{position:relative;width:1080px;height:1920px;overflow:hidden;color:#fff;font-family:'JetBrains Mono',monospace}
.abs{position:absolute}
.cover{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.tag{position:absolute;right:30px;top:24px;z-index:90;font:700 20px 'JetBrains Mono',monospace;letter-spacing:.2em;color:rgba(255,255,255,.55)}
.hud{font-family:'JetBrains Mono',monospace;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
.disp{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;text-transform:uppercase;line-height:.9}
.scan{position:absolute;inset:0;z-index:80;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(0,0,0,.18) 0 2px,transparent 2px 5px)}
.y{color:#FFD400}.r{color:#FF3B2F}.c{color:#35D7FF}
/* SHOWDOWN */
.sdbar{position:absolute;left:40px;right:40px;z-index:30;display:flex;justify-content:center;gap:22px;align-items:center;
  font:700 30px 'JetBrains Mono',monospace;letter-spacing:.14em;color:#fff;background:linear-gradient(90deg,transparent,rgba(10,5,40,.88) 12%,rgba(10,5,40,.88) 88%,transparent);
  padding:18px 0;border-top:3px solid #FFD400;border-bottom:3px solid #FF3B2F}
.burst{position:absolute;inset:-30%;z-index:0;background:repeating-conic-gradient(from 0deg at 50% 42%,rgba(255,212,0,.18) 0 3deg,transparent 3deg 12deg)}
.sdplate{position:absolute;left:44px;right:44px;z-index:20;background:linear-gradient(180deg,rgba(12,6,40,.92),rgba(12,6,40,.97));
  border:4px solid #FFD400;box-shadow:0 0 0 4px #FF3B2F,0 20px 60px rgba(0,0,0,.6);padding:26px 34px 18px;transform:skewX(-4deg)}
.sdplate > *{transform:skewX(4deg)}
.st{display:grid;grid-template-columns:210px 1fr 64px;align-items:center;gap:16px;font:700 26px 'JetBrains Mono',monospace;letter-spacing:.12em;padding:7px 0}
.st i{height:24px;display:block;background:#1d1240;border:2px solid rgba(255,255,255,.4);transform:skewX(-16deg)}
.st u{display:block;height:100%}
.st b{text-align:right}
.kv{display:flex;justify-content:space-between;font:700 26px 'JetBrains Mono',monospace;letter-spacing:.12em;padding:15px 0;border-top:2px solid rgba(255,212,0,.35)}
.kv span{color:rgba(255,255,255,.62)}
.hb{position:absolute;z-index:40;top:60px}
.hb .nm{font:700 30px 'JetBrains Mono',monospace;letter-spacing:.12em;text-shadow:0 3px 0 #000;margin-bottom:8px}
.hb i{display:block;height:40px;border:4px solid #fff;background:#5b0d10;transform:skewX(-18deg);box-shadow:0 6px 0 rgba(0,0,0,.5)}
.hb u{display:block;height:100%;background:linear-gradient(#FFE14D,#FF9F00)}
/* OUTLAWS */
.west{font-family:'Rye',serif;color:#2a1206;text-transform:uppercase}
.smk{font-family:'Smokum',serif;text-transform:uppercase}
.sign{position:absolute;z-index:20;text-align:center;font-family:'Rye',serif;color:#f6dfae;
  text-shadow:0 2px 0 #2a1006,0 0 10px rgba(0,0,0,.6);transform:rotate(-2.4deg)}
.photo{position:absolute;z-index:10;border:12px solid #2a1206;box-shadow:inset 0 0 40px rgba(60,25,5,.7),0 6px 0 rgba(42,18,6,.4);overflow:hidden}
.photo img{width:100%;height:100%;object-fit:cover;object-position:center 8%}
.mini{position:absolute;z-index:10;width:440px;height:760px;background:url(PAPER) center/cover;box-shadow:0 26px 40px rgba(0,0,0,.6)}
.mini .pic{position:absolute;left:58px;right:58px;top:170px;height:340px;border:8px solid #2a1206;overflow:hidden}
.mini .pic img{width:100%;height:100%;object-fit:cover;object-position:center 8%;filter:sepia(.85) contrast(1.15) brightness(.95)}
"""
CSS = CSS.replace("url(PAPER)", f"url({PAPER})")


def sd_poster():
    return f"""
<div class="board" id="sd-poster" style="background:#0a0520">
  <img class="cover" src="{STAGE}" style="object-position:48% 50%;filter:saturate(1.15)">
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(6,3,24,.85) 0%,rgba(6,3,24,.15) 30%,rgba(6,3,24,0) 55%,rgba(6,3,24,.75) 82%,rgba(6,3,24,.95))"></div>
  <img src="{SDLOGO}" class="abs" style="left:30px;width:1020px;top:110px;z-index:10">
  <img src="{DUO}" class="abs" style="left:50%;width:1020px;margin-left:-510px;bottom:150px;z-index:12;filter:drop-shadow(0 0 34px rgba(255,190,0,.35))">
  <div class="sdbar" style="bottom:150px"><span class="y">ROUND 1</span><span>MON 4 JAN</span><span class="r">5:30 PM</span></div>
  <div class="hud" style="position:absolute;bottom:80px;left:0;right:0;text-align:center;font-size:28px;z-index:30;color:#fff">10 NIGHTS · EVERYONE GETS A RIVAL</div>
  <div class="scan"></div><div class="tag">PITCH · OWNER'S ART</div>
</div>"""


def sd_card():
    stats = [("POWER", 86, "#FF3B2F"), ("DEFENCE", 74, "#35D7FF"), ("CLUTCH", 92, "#FFD400"), ("STAMINA", 81, "#7DFF5A")]
    bars = "".join(f'<div class="st"><span>{n}</span><i><u style="width:{v}%;background:{c}"></u></i><b>{v}</b></div>' for n, v, c in stats)
    return f"""
<div class="board" id="sd-card" style="background:radial-gradient(90% 60% at 50% 38%,#5a10b8,#2a0560 55%,#0b0220)">
  <div class="burst"></div>
  <div class="hud y" style="position:absolute;top:70px;left:60px;font-size:30px;z-index:5">PLAYER SELECT · FIGHTER 07</div>
  <div class="disp" style="position:absolute;top:110px;left:40px;font-size:205px;z-index:2;color:transparent;-webkit-text-stroke:4px rgba(255,212,0,.45)">AAMIR</div>
  <img src="{AAMIR}" class="abs" style="left:50%;width:880px;margin-left:-440px;top:200px;z-index:6;filter:drop-shadow(0 0 30px rgba(53,215,255,.45))">
  <div class="sdplate" style="top:1200px">
    <div class="disp" style="font-size:120px;text-shadow:0 7px 0 #FF3B2F">AAMIR</div>
    <div class="hud y" style="font-size:32px;margin:8px 0 6px">"THE CLOSER" · AL SAADI</div>
    <div class="kv"><span>SPECIAL MOVE</span><b class="r">BANDEJA BREAKER</b></div>
    {bars}
    <div class="kv"><span>RIVAL</span><b class="c">HAMED AMRI</b></div>
  </div>
  <div class="scan"></div><div class="tag">PITCH · STATS ILLUSTRATIVE</div>
</div>"""


def sd_vs():
    return f"""
<div class="board" id="sd-vs" style="background:#0a0520">
  <img class="cover" src="{STAGE}" style="object-position:50% 50%;filter:saturate(1.1) brightness(.75)">
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(115deg,rgba(255,59,47,.55) 0 49.6%,transparent 49.6% 50.4%,rgba(53,215,255,.5) 50.4%)"></div>
  <div class="abs" style="left:50%;top:-10%;bottom:-10%;width:14px;margin-left:-7px;background:#fff;z-index:3;transform:rotate(25deg);box-shadow:0 0 40px #fff"></div>
  <div class="hb" style="left:40px;width:450px"><div class="nm">HAMED</div><i><u style="width:100%"></u></i></div>
  <div class="disp y" style="position:absolute;top:66px;left:0;right:0;text-align:center;font-size:92px;z-index:40;text-shadow:0 6px 0 #FF3B2F">99</div>
  <div class="hb" style="right:40px;width:450px;text-align:right"><div class="nm">AAMIR</div><i style="transform:skewX(18deg)"><u style="width:100%;margin-left:auto"></u></i></div>
  <img src="{HAMED}" class="abs" style="left:-50px;top:200px;width:640px;z-index:10;filter:drop-shadow(0 0 30px rgba(255,59,47,.6))">
  <img src="{AAMIR}" class="abs" style="right:-30px;top:430px;width:600px;z-index:11;filter:drop-shadow(0 0 30px rgba(53,215,255,.6))">
  <div class="disp" style="position:absolute;top:1230px;left:0;right:0;text-align:center;font-size:280px;z-index:20;color:#fff;-webkit-text-stroke:7px #0a0520;text-shadow:12px 12px 0 #FF3B2F,-8px -6px 0 #35D7FF">VS</div>
  <div class="sdbar" style="top:1500px"><span class="y">NIGHT ONE</span><span>YOUR RIVAL IS…</span></div>
  <div class="disp y" style="position:absolute;top:1610px;left:0;right:0;text-align:center;font-size:170px;z-index:30;text-shadow:0 9px 0 #FF3B2F,0 0 50px rgba(255,212,0,.55)">FIGHT!</div>
  <div class="scan"></div><div class="tag">PITCH · RIVAL REVEAL</div>
</div>"""


def ow_poster():
    return f"""
<div class="board" id="ow-poster">
  <img class="cover" src="{WEST}">
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(40,12,2,.55),rgba(40,12,2,0) 30%)"></div>
  <img src="{OWLOGO}" class="abs" style="left:40px;width:1000px;top:90px;z-index:10;filter:drop-shadow(0 10px 16px rgba(40,12,2,.6))">
  <div class="sign" style="left:42px;width:470px;top:1480px">
    <div style="font-size:30px;letter-spacing:.08em">RIDES IN</div>
    <div style="font-size:62px;line-height:1.05;margin-top:4px">MON 4 JAN</div>
    <div style="font-size:30px;letter-spacing:.08em;margin-top:6px">5:30 PM</div>
  </div>
  <div class="abs smk" style="right:46px;bottom:150px;width:470px;text-align:right;z-index:20;font-size:44px;line-height:1.1;color:#fff1cc;text-shadow:0 3px 0 #3a1306,0 0 18px rgba(40,12,2,.8)">
    BOUNTIES ON<br>THE TOP THREE<br><span style="font-size:32px">TEN NIGHTS · ONE TOWN</span></div>
  <div class="tag" style="color:rgba(255,240,210,.75)">PITCH · OWNER'S ART</div>
</div>"""


def ow_wanted():
    return f"""
<div class="board" id="ow-wanted">
  <img class="cover" src="{PAPER}">
  <div class="west abs" style="top:170px;left:0;right:0;text-align:center;font-size:190px;letter-spacing:.02em;line-height:1">WANTED</div>
  <div class="smk abs" style="top:385px;left:0;right:0;text-align:center;font-size:44px;color:#4a1e0a">FOR BEATING EVERYBODY · ON ANY COURT</div>
  <div class="photo" style="left:150px;right:150px;top:470px;height:760px"><img src="{OUTLAW}"></div>
  <div class="west abs" style="top:1270px;left:0;right:0;text-align:center;font-size:96px;line-height:1">AAMIR AL SAADI</div>
  <div class="smk abs" style="top:1385px;left:0;right:0;text-align:center;font-size:46px;color:#4a1e0a">ALIAS "THE CLOSER" · #1 ON THE TABLE</div>
  <div class="west abs" style="top:1470px;left:0;right:0;text-align:center;font-size:52px;letter-spacing:.2em">— REWARD —</div>
  <div class="west abs" style="top:1535px;left:0;right:0;text-align:center;font-size:170px;line-height:1;color:#7a1a0a">+5 PTS</div>
  <div class="smk abs" style="top:1720px;left:0;right:0;text-align:center;font-size:40px;color:#4a1e0a">TO WHOEVER TAKES HIM DOWN · VOL.11</div>
  <div class="tag" style="color:rgba(60,25,5,.6)">PITCH · BOUNTY ILLUSTRATIVE</div>
</div>"""


def ow_board():
    def mini(x, y, rot, pic, name, pts, rank, sepia):
        f = "" if not sepia else ""
        return (f'<div class="mini" style="left:{x}px;top:{y}px;transform-origin:50% 0;transform:rotate({rot}deg) scale(.8)">'
                f'<div class="west" style="position:absolute;top:48px;left:0;right:0;text-align:center;font-size:76px">WANTED</div>'
                f'<div class="smk" style="position:absolute;top:128px;left:0;right:0;text-align:center;font-size:30px;color:#4a1e0a">{rank}</div>'
                f'<div class="pic"><img src="{pic}" style="{f}"></div>'
                f'<div class="west" style="position:absolute;top:540px;left:20px;right:20px;text-align:center;font-size:44px;line-height:1.05">{name}</div>'
                f'<div class="west" style="position:absolute;top:640px;left:0;right:0;text-align:center;font-size:72px;color:#7a1a0a">{pts}</div></div>')
    return f"""
<div class="board" id="ow-board">
  <img class="cover" src="{WEST}" style="filter:blur(3px) brightness(.55)">
  <div class="abs" style="inset:0;z-index:1;background:repeating-linear-gradient(90deg,rgba(60,28,10,.82) 0 176px,rgba(30,12,4,.9) 176px 180px)"></div>
  <img src="{OWLOGO}" class="abs" style="left:150px;width:780px;top:70px;z-index:10">
  <div class="smk abs" style="top:470px;left:0;right:0;text-align:center;font-size:58px;z-index:10;color:#fff1cc;text-shadow:0 3px 0 #000">THE BOUNTY BOARD · AFTER NIGHT 3</div>
  {mini(320, 560, -2, OUTLAW, "AAMIR AL SAADI", "+5 PTS", "#1 · THE CLOSER", False)}
  {mini(40, 1210, 3, HASSAN, "HASSAN SALHI", "+4 PTS", "#2", True)}
  {mini(600, 1220, -4, QUSAI, "QUSAI", "+3 PTS", "#3", True)}
  <div class="tag" style="color:rgba(255,240,210,.7)">PITCH · BIG SCREEN</div>
</div>"""


if __name__ == "__main__":
    html = ("<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>"
            + sd_poster() + sd_card() + sd_vs() + ow_poster() + ow_wanted() + ow_board() + "</body></html>")
    open(os.path.join(OUT, "showdown-mock.html"), "w").write(html)
    print("wrote", os.path.join(OUT, "showdown-mock.html"))
