# -*- coding: utf-8 -*-
"""SHOWDOWN (Vol.11 pitch) — six more screens on the owner's art: character
select, app home, high scores, the K.O. post, the tournament tree and the
champions. 1080x1920. Every figure is ILLUSTRATIVE (a Showdown table does
not exist yet); the names are real players.

  python3.13 ops/mock-showdown-pages.py && \
  OUT=brand/themes-vol11/pitch IDS=sd-select,sd-home,sd-scores,sd-ko,sd-tree,sd-champ node ops/render-mock-showdown.mjs
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("va", os.path.join(HERE, "ops", "mock-vol11-art.py"))
va = importlib.util.module_from_spec(spec)
spec.loader.exec_module(va)
STAGE, SDLOGO, DUO, HAMED, AAMIR, CSS = va.STAGE, va.SDLOGO, va.DUO, va.HAMED, va.AAMIR, va.CSS
portrait, SP = va.portrait, va.SP

R = json.load(open(os.path.join(SP, "showdown", "roster.json")))
ID = {n: p for p, n in R}
face = lambda n: portrait(ID[n])
first = lambda n: n.split(" ")[0].upper()

EXTRA = """
.disp{white-space:nowrap}
.panel{position:absolute;left:44px;right:44px;z-index:20;background:rgba(12,6,40,.9);border:4px solid #FFD400;box-shadow:0 0 0 4px #FF3B2F,0 20px 50px rgba(0,0,0,.6)}
.ph{font:700 26px 'JetBrains Mono',monospace;letter-spacing:.2em;color:#FFD400;padding:16px 26px 10px;border-bottom:2px solid rgba(255,212,0,.35)}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.tl{position:relative;aspect-ratio:1/1.12;overflow:hidden;border:4px solid #35D7FF;background:#160a3c;transform:skewX(-6deg)}
.tl img{width:120%;height:100%;margin-left:-10%;object-fit:cover;object-position:center 8%;transform:skewX(6deg)}
.tl b{position:absolute;left:0;right:0;bottom:0;font:700 20px 'JetBrains Mono',monospace;letter-spacing:.08em;text-align:center;padding:5px 0;background:rgba(10,5,32,.85);transform:skewX(6deg)}
.tl[data-p1]{border-color:#FFD400;box-shadow:0 0 0 5px #FF3B2F,0 0 40px rgba(255,212,0,.8);z-index:3}
.tl[data-p1]::after{content:"P1";position:absolute;top:6px;left:12px;font:900 28px 'Archivo',sans-serif;color:#FFD400;text-shadow:0 3px 0 #000;transform:skewX(6deg)}
.tl[data-p2]{border-color:#FF3B2F;box-shadow:0 0 0 5px #35D7FF;z-index:2}
.tl[data-p2]::after{content:"P2";position:absolute;top:6px;right:12px;font:900 28px 'Archivo',sans-serif;color:#FF3B2F;text-shadow:0 3px 0 #000;transform:skewX(6deg)}
.hs{display:grid;grid-template-columns:136px 84px 1fr 110px;align-items:center;gap:18px;padding:12px 26px;font:700 32px 'JetBrains Mono',monospace;letter-spacing:.06em;border-bottom:1px solid rgba(255,255,255,.1)}
.hs .rk{font:italic 900 44px 'Archivo',sans-serif;font-variation-settings:'wdth' 125,'wght' 900}
.hs .av{width:84px;height:84px;border:3px solid #35D7FF;overflow:hidden}
.hs .av img{width:100%;height:100%;object-fit:cover;object-position:center 8%}
.hs .pt{text-align:right;color:#FFD400}
.hs[data-top="1"] .rk{color:#FFD400}.hs[data-top="2"] .rk{color:#d9e4ff}.hs[data-top="3"] .rk{color:#ff9a4d}
.row2{display:flex;justify-content:space-between;align-items:center;font:700 28px 'JetBrains Mono',monospace;letter-spacing:.1em;padding:16px 26px;border-top:2px solid rgba(255,212,0,.25)}
.row2 span{color:rgba(255,255,255,.65)}
.mt{position:absolute;z-index:20;width:440px;background:rgba(12,6,40,.92);border:3px solid #35D7FF;transform:skewX(-6deg)}
.mt > div{display:flex;justify-content:space-between;padding:10px 18px;font:700 26px 'JetBrains Mono',monospace;letter-spacing:.06em;transform:skewX(6deg)}
.mt > div + div{border-top:1px solid rgba(255,255,255,.15)}
.mt .w{color:#FFD400}.mt .l{color:rgba(255,255,255,.5)}
.mt[data-final]{border:5px solid #FFD400;box-shadow:0 0 0 5px #FF3B2F,0 0 50px rgba(255,212,0,.5);width:560px}
.lbl{position:absolute;z-index:20;font:700 24px 'JetBrains Mono',monospace;letter-spacing:.22em;color:#35D7FF}
.conf{position:absolute;inset:0;z-index:15;pointer-events:none;
  background:radial-gradient(circle,#FFD400 3px,transparent 4px) 0 0/90px 110px,radial-gradient(circle,#FF3B2F 3px,transparent 4px) 40px 50px/120px 90px,radial-gradient(circle,#35D7FF 3px,transparent 4px) 70px 20px/150px 130px;opacity:.85}
"""

TOP = [("Aamir Al Saadi", 52), ("Hassan Salhi", 48), ("Qusai", 40), ("Hamed Amri", 34), ("Omer Al Rusheidi", 30),
       ("amjad", 28), ("A10", 28), ("Talal Hasni", 26), ("Nawaf Wahaibi", 24), ("Faisal Al Harthi", 22)]


def select():
    names = ["Aamir Al Saadi", "Hamed Amri", "Hassan Salhi", "Qusai", "Omer Al Rusheidi", "Talal Hasni", "Jamal Hasni", "Nawaf Wahaibi",
             "Majdi", "amjad", "A10", "Sulieman", "Basil", "Anas", "Laith", "Ali"]
    tiles = "".join(f'<div class="tl"{" data-p1" if n == "Aamir Al Saadi" else (" data-p2" if n == "Hamed Amri" else "")}>'
                    f'<img src="{face(n)}"><b>{first(n)}</b></div>' for n in names)
    return f"""
<div class="board" id="sd-select" style="background:radial-gradient(90% 50% at 50% 30%,#3c0d8a,#140433 60%,#06021a)">
  <div class="burst" style="opacity:.6"></div>
  <img src="{SDLOGO}" class="abs" style="left:240px;width:600px;top:50px;z-index:10">
  <div class="disp" style="position:absolute;top:350px;left:0;right:0;text-align:center;font-size:62px;z-index:10;text-shadow:0 6px 0 #FF3B2F">SELECT YOUR FIGHTER</div>
  <div class="abs" style="left:60px;right:60px;top:500px;z-index:10"><div class="tiles">{tiles}</div></div>
  <div class="sdbar" style="top:1560px"><span class="y">P1 AAMIR</span><span>×</span><span class="r">P2 HAMED</span></div>
  <div class="hud" style="position:absolute;top:1680px;left:0;right:0;text-align:center;font-size:30px;z-index:20">CHECK IN · PICK YOUR PARTNER · PRESS START</div>
  <div class="scan"></div><div class="tag">PITCH · CHECK-IN</div>
</div>"""


def home():
    return f"""
<div class="board" id="sd-home" style="background:linear-gradient(#0b0326,#160640 50%,#09021e)">
  <img class="cover" src="{STAGE}" style="height:760px;object-position:50% 40%;filter:brightness(.7) saturate(1.1)">
  <div class="abs" style="left:0;right:0;top:0;height:760px;z-index:1;background:linear-gradient(rgba(11,3,38,.2),rgba(11,3,38,1))"></div>
  <img src="{SDLOGO}" class="abs" style="left:40px;width:420px;top:40px;z-index:10">
  <div class="hud y" style="position:absolute;top:70px;right:50px;font-size:24px;z-index:10;text-align:right">YOU · AAMIR<br><span class="c">RANK #1 · 52 PTS</span></div>
  <img src="{AAMIR}" class="abs" style="right:-40px;top:180px;width:520px;z-index:5">
  <div class="abs" style="left:56px;top:300px;width:560px;z-index:10">
    <div class="hud c" style="font-size:26px">NEXT FIGHT</div>
    <div class="disp" style="font-size:104px;margin-top:8px;text-shadow:0 6px 0 #FF3B2F">ROUND 3</div>
    <div class="hud" style="font-size:32px;margin-top:10px">MON 11 JAN · 5:30 PM</div>
    <div class="hud y" style="font-size:24px;margin-top:20px">STAGE: MUTTRAH CORNICHE</div>
  </div>
  <div class="panel" style="top:820px">
    <div class="ph">YOUR RIVAL</div>
    <div style="display:flex;align-items:center;gap:26px;padding:20px 26px">
      <div style="width:150px;height:150px;border:4px solid #FF3B2F;overflow:hidden"><img src="{face('Hamed Amri')}" style="width:100%;height:100%;object-fit:cover;object-position:center 8%"></div>
      <div style="flex:1"><div class="disp" style="font-size:72px">HAMED</div>
        <div class="hud" style="font-size:26px;margin-top:6px">YOU LEAD <span class="y">2 – 1</span> · BEAT HIM: <span class="r">+3 PTS</span></div></div>
    </div>
  </div>
  <div class="panel" style="top:1140px">
    <div class="ph">HIGH SCORES</div>
    {''.join(f'<div class="hs" data-top="{i+1}" style="grid-template-columns:90px 70px 1fr 120px;padding:9px 26px;font-size:28px"><span class="rk" style="font-size:36px">{["1ST","2ND","3RD","4TH","5TH"][i]}</span><span class="av" style="width:70px;height:70px"><img src="{face(n)}"></span><span>{first(n)}</span><span class="pt">{p}</span></div>' for i, (n, p) in enumerate(TOP[:5]))}
  </div>
  <div class="scan"></div><div class="tag">PITCH · APP HOME</div>
</div>"""


def scores():
    rows = "".join(f'<div class="hs" data-top="{i+1}"><span class="rk">{["1ST","2ND","3RD","4TH","5TH","6TH","7TH","8TH","9TH","10TH"][i]}</span>'
                   f'<span class="av"><img src="{face(n)}"></span><span>{n.upper()}</span><span class="pt">{p}</span></div>'
                   for i, (n, p) in enumerate(TOP))
    return f"""
<div class="board" id="sd-scores" style="background:radial-gradient(80% 50% at 50% 20%,#3a0d88,#0d0328 70%)">
  <div class="burst" style="opacity:.45"></div>
  <img src="{SDLOGO}" class="abs" style="left:290px;width:500px;top:50px;z-index:10">
  <div class="disp y" style="position:absolute;top:300px;left:0;right:0;text-align:center;font-size:104px;z-index:10;text-shadow:0 8px 0 #FF3B2F">HIGH SCORES</div>
  <div class="panel" style="top:500px">{rows}</div>
  <div class="hud" style="position:absolute;top:1640px;left:0;right:0;text-align:center;font-size:28px;z-index:20">AFTER ROUND 2 OF 10 · BEAT YOUR RIVAL FOR +3</div>
  <div class="scan"></div><div class="tag">PITCH · FIGURES ILLUSTRATIVE</div>
</div>"""


def ko():
    return f"""
<div class="board" id="sd-ko" style="background:#0a0520">
  <img class="cover" src="{STAGE}" style="object-position:55% 50%;filter:brightness(.6) saturate(1.2)">
  <div class="burst" style="z-index:1;opacity:.9"></div>
  <img src="{DUO}" class="abs" style="left:50%;width:1000px;margin-left:-500px;top:470px;z-index:6;filter:drop-shadow(0 0 40px rgba(255,212,0,.5))">
  <div class="disp" style="position:absolute;top:120px;left:0;right:0;text-align:center;font-size:330px;z-index:10;color:#FFD400;-webkit-text-stroke:8px #2a0505;text-shadow:14px 14px 0 #FF3B2F,0 0 60px rgba(255,212,0,.6)">K.O.!</div>
  <div class="sdbar" style="top:1430px"><span class="y">QUARTER-FINAL 2</span></div>
  <div class="disp" style="position:absolute;top:1530px;left:0;right:0;text-align:center;font-size:88px;z-index:20;text-shadow:0 6px 0 #FF3B2F">AAMIR &amp; HAMED</div>
  <div class="sdbar" style="top:1650px;font-size:32px"><span>BEAT TALAL &amp; JAMAL</span><span class="y">6 – 2</span><span class="r">COMBO ×3</span></div>
  <div class="scan"></div><div class="tag">PITCH · RESULT POST</div>
</div>"""


def tree():
    def m(x, y, a, sa, b, sb, final=False):
        wa, wb = ("w", "l") if sa > sb else ("l", "w")
        return (f'<div class="mt" style="left:{x}px;top:{y}px"{" data-final" if final else ""}>'
                f'<div class="{wa}"><span>{a}</span><b>{sa}</b></div><div class="{wb}"><span>{b}</span><b>{sb}</b></div></div>')
    return f"""
<div class="board" id="sd-tree" style="background:radial-gradient(90% 50% at 50% 40%,#2e0b70,#0a0224 70%)">
  <div class="burst" style="opacity:.35"></div>
  <img src="{SDLOGO}" class="abs" style="left:290px;width:500px;top:50px;z-index:10">
  <div class="disp" style="position:absolute;top:290px;left:0;right:0;text-align:center;font-size:80px;z-index:10;text-shadow:0 6px 0 #FF3B2F">ROAD TO THE BOSS</div>
  <div class="lbl" style="left:70px;top:470px">QUARTER-FINALS</div>
  {m(60, 510, "OMER & QUSAI", 6, "LAITH & ALI", 3)}
  {m(60, 680, "HASSAN & WATHAB", 6, "NAWAF & MAJDI", 5)}
  {m(580, 510, "AAMIR & HAMED", 6, "TALAL & JAMAL", 2)}
  {m(580, 680, "AMJAD & A10", 6, "FAISAL & MO", 4)}
  <div class="lbl" style="left:70px;top:900px">SEMI-FINALS</div>
  {m(60, 940, "OMER & QUSAI", 6, "HASSAN & WATHAB", 4)}
  {m(580, 940, "AAMIR & HAMED", 6, "AMJAD & A10", 5)}
  <div class="lbl" style="left:0;right:0;text-align:center;top:1160px;color:#FFD400">FINAL BOSS</div>
  {m(260, 1200, "OMER & QUSAI", 9, "AAMIR & HAMED", 5, True)}
  <div class="disp y" style="position:absolute;top:1450px;left:0;right:0;text-align:center;font-size:96px;z-index:20;text-shadow:0 7px 0 #FF3B2F">OMER &amp; QUSAI</div>
  <div class="hud" style="position:absolute;top:1590px;left:0;right:0;text-align:center;font-size:32px;z-index:20">CHAMPIONS · ROUND 2</div>
  <div class="scan"></div><div class="tag">PITCH · BRACKET</div>
</div>"""


def champ():
    return f"""
<div class="board" id="sd-champ" style="background:radial-gradient(70% 45% at 50% 45%,#ffcf3a,#ff6a00 35%,#7a0a1a 70%,#1a0410)">
  <div class="burst" style="opacity:1"></div><div class="conf"></div>
  <img src="{SDLOGO}" class="abs" style="left:290px;width:500px;top:50px;z-index:20">
  <div class="disp" style="position:absolute;top:290px;left:0;right:0;text-align:center;font-size:250px;z-index:20;color:#fff;-webkit-text-stroke:7px #2a0505;text-shadow:12px 12px 0 #2a0505;line-height:.95">YOU<br>WIN!</div>
  <img src="{DUO}" class="abs" style="left:50%;width:960px;margin-left:-480px;top:560px;z-index:10;filter:drop-shadow(0 0 50px rgba(255,255,255,.55))">
  <div class="panel" style="top:1430px;text-align:center;padding:22px 0">
    <div class="hud y" style="font-size:28px">ROUND 2 CHAMPIONS</div>
    <div class="disp" style="font-size:80px;margin-top:8px;text-shadow:0 6px 0 #FF3B2F">AAMIR &amp; HAMED</div>
    <div class="hud" style="font-size:28px;margin-top:10px">14 OMR VOUCHER EACH · +30 PTS</div>
  </div>
  <div class="hud" style="position:absolute;top:1740px;left:0;right:0;text-align:center;font-size:30px;z-index:20;color:#fff">CONTINUE? <span class="y">ROUND 3 · MON 11 JAN</span></div>
  <div class="scan"></div><div class="tag">PITCH · CHAMPIONS</div>
</div>"""


if __name__ == "__main__":
    html = ("<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + EXTRA + "</style></head><body>"
            + select() + home() + scores() + ko() + tree() + champ() + "</body></html>")
    open(os.path.join(SP, "showdown", "showdown-mock.html"), "w").write(html)
    print("wrote")
