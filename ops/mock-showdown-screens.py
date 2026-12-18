# -*- coding: utf-8 -*-
"""SHOWDOWN (Vol.11) — how the APP looks in the owner's pixel-fighter
direction (18 Dec 2026, "I want a theme like this next season" + "a mock up
of how it looks like"). Six 1080x1920 boards: the phone home, the big screen
with live scores as HEALTH BARS, the K.O. takeover (the owner's own Majdi art),
PRESS START check-in (+2 by 6 PM), the tournament bracket, and HERE COMES A
NEW CHALLENGER for a first-timer.

Shares the CSS and the pixelated stand-in portraits with mock-showdown-pixel.py.
Every name, score and figure is ILLUSTRATIVE.

  python3.13 ops/mock-showdown-screens.py && \
  OUT=brand/themes-vol11/pixel FACE=P2P IDS=sd-home,sd-wall,sd-ko,sd-start,sd-bracket,sd-new node ops/render-mock-showdown.mjs
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mp", os.path.join(HERE, "mock-showdown-pixel.py"))
mp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mp)
px, art, CSS, SP = mp.px, mp.art, mp.CSS, mp.SP

KO3 = art("px-ko-majdi.jpg")
KO3_P = art("px-ko-majdi.jpg", box=(240, 190, 1000, 941))   # Majdi, standing

EXTRA = """
.hdr{position:absolute;left:0;right:0;top:0;height:120px;z-index:30;display:flex;align-items:center;justify-content:space-between;padding:0 40px;
  background:#0b0626;border-bottom:6px solid #fff;box-shadow:0 6px 0 #2a1a6e}
.mini{font:44px 'P2P',monospace;color:#FFD400;text-shadow:4px 4px 0 #FF3B2F}
.chip{font:18px 'P2P',monospace;padding:10px 14px;border:4px solid #35D7FF;color:#35D7FF}
.panel{position:absolute;z-index:10;background:rgba(11,6,38,.92);border:6px solid #fff;box-shadow:0 0 0 6px #2a1a6e,8px 8px 0 6px #000;padding:26px}
.lbl{font:20px 'P2P',monospace;color:#35D7FF;margin-bottom:18px}
.face{width:96px;height:96px;border:5px solid #fff;overflow:hidden;background:#000;box-shadow:4px 4px 0 #000;flex:none}
.face img{width:100%;height:100%;object-fit:cover;object-position:center 0}
.row{display:flex;align-items:center;gap:18px}
.btn{font:24px 'P2P',monospace;text-align:center;padding:22px 10px;border:6px solid #fff;background:#FF3B2F;color:#fff;box-shadow:6px 6px 0 #000}
.btn.y{background:#FFD400;color:#120a2e}.btn.c{background:#35D7FF;color:#120a2e}.btn.k{background:#1a0f3c}
.nav{position:absolute;left:0;right:0;bottom:0;height:150px;z-index:30;background:#0b0626;border-top:6px solid #fff;display:grid;grid-template-columns:repeat(5,1fr);padding:0 24px;align-items:center;text-align:center;font:17px 'P2P',monospace;color:#9a8fd6}
.nav b{display:block;font-size:34px;margin-bottom:12px;color:#fff;font-weight:400}
.nav .on{color:#FFD400}.nav .on b{color:#FFD400}
.hp{position:relative;height:34px;border:5px solid #fff;background:#5b0d10;box-shadow:4px 4px 0 #000}
.hp u{position:absolute;top:0;bottom:0;background:linear-gradient(#ffe866 0 50%,#ffc400 50%)}
.hp.l u{left:0}.hp.rr u{right:0}
.court{position:relative;padding:22px 24px}
.court .t{display:flex;justify-content:space-between;font:20px 'P2P',monospace;margin-bottom:16px}
.vsrow{display:grid;grid-template-columns:1fr 130px 1fr;gap:14px;align-items:center}
.nm{font:22px 'P2P',monospace;line-height:1.5}
.sc{font:56px 'P2P',monospace;text-align:center;color:#FFD400;text-shadow:4px 4px 0 #FF3B2F}
.pair{display:grid;grid-template-columns:100px 100px 1fr 190px;gap:16px;align-items:center;padding:14px 0;border-bottom:4px dashed #2a1a6e}
.pair .face{width:100px;height:100px}
.ok{font:20px 'P2P',monospace;color:#7DFF5A;text-align:right}
.wait{font:20px 'P2P',monospace;color:#FF3B2F;text-align:right}
.bk{position:absolute;z-index:10;border:5px solid #fff;background:#0b0626;box-shadow:5px 5px 0 #000;padding:12px 16px;font:19px 'P2P',monospace;line-height:1.7;width:300px}
.bk .w{color:#FFD400}.bk .l{color:#6b62a8}
.bk i{float:right;font-style:normal}
.ln{position:absolute;z-index:5;background:#fff}
"""


def faces(*names, cls="face"):
    return "".join(f'<div class="{cls}"><img src="{px(n, 30, 160)}"></div>' for n in names)


def home():
    top = [("1", "AAMIR", "Aamir Al Saadi", 52), ("2", "HASSAN", "Hassan Salhi", 48), ("3", "QUSAI", "Qusai", 40),
           ("4", "HAMED", "Hamed Amri", 34), ("5", "OMER", "Omer Al Rusheidi", 30)]
    rows = "".join(f'<div class="row" style="padding:10px 0;font:26px \'P2P\',monospace"><span class="y" style="width:60px">{r}</span>'
                   f'{faces(f)}<span style="flex:1">{n}</span><span class="c">{p:05d}</span></div>' for r, n, f, p in top)
    return f"""
<div class="board" id="sd-home">
  <div class="stars"></div>
  <div class="hdr"><span class="mini">SHOWDOWN</span><span class="chip">VOL.11</span></div>
  <div class="panel" style="left:40px;right:40px;top:170px;height:520px;padding:0;overflow:hidden;border-color:#FFD400">
    <img src="{KO3}" style="width:100%;height:100%;object-fit:cover;object-position:30% 50%">
    <div class="abs" style="left:0;right:0;bottom:0;padding:22px 26px;background:linear-gradient(transparent,rgba(11,6,38,.95) 40%)">
      <div class="p y" style="font-size:22px">NEXT FIGHT</div>
      <div class="p" style="font-size:44px;margin-top:12px;text-shadow:4px 4px 0 #FF3B2F">ROUND 3</div>
      <div class="p c" style="font-size:22px;margin-top:12px">MON 11 JAN · 5:30 PM</div></div></div>
  <div class="panel" style="left:40px;right:40px;top:740px">
    <div class="lbl">YOUR FIGHTER</div>
    <div class="row">{faces("Majdi")}<div style="flex:1"><div class="p" style="font-size:30px">MAJDI</div>
      <div class="p y" style="font-size:20px;margin-top:10px">10TH · 00024 PTS</div></div>
      <div class="p g" style="font-size:20px;text-align:right">RIVAL<br><span class="c">NAWAF</span><br>+0</div></div>
    <div class="p" style="font-size:18px;margin-top:20px;color:#9a8fd6">PRESS START BY 6 PM ON THE KIOSK: +2</div></div>
  <div class="panel" style="left:40px;right:40px;top:1110px">
    <div class="lbl">HIGH SCORES</div>{rows}</div>
  <div class="nav"><div class="on"><b>&#9632;</b>HOME</div><div><b>&#9650;</b>SCORES</div><div><b>&#9679;</b>FIGHTS</div><div><b>&#9670;</b>ROSTER</div><div><b>&#9733;</b>ME</div></div>
  <div class="scan"></div><div class="tag">MOCKUP · PHONE</div>
</div>"""


def court(no, stage, a, b, sa, sb, st):
    fa, fb = faces(*a[1]), faces(*b[1])
    pa, pb = round(100 * (6 - sb) / 6), round(100 * (6 - sa) / 6)   # your health = games the other side still needs
    return f"""<div class="panel court" style="position:relative;margin-bottom:16px">
  <div class="t"><span class="y">COURT {no}</span><span class="c">STAGE {stage}</span><span class="{'g' if st=='FIGHT!' else 'r'}">{st}</span></div>
  <div class="vsrow" style="margin-bottom:14px"><div class="hp l"><u style="width:{pa}%"></u></div><div class="sc" style="font-size:40px">{sa}-{sb}</div><div class="hp rr"><u style="width:{pb}%"></u></div></div>
  <div class="vsrow"><div class="row" style="gap:10px">{fa}</div><div></div><div class="row" style="gap:10px;justify-content:flex-end">{fb}</div></div>
  <div class="vsrow" style="margin-top:12px"><div class="nm">{a[0]}</div><div class="p" style="text-align:center;font-size:26px;color:#FF3B2F">VS</div><div class="nm" style="text-align:right">{b[0]}</div></div>
</div>"""


def wall():
    cs = [court(1, "A", ("MAJDI<br>NAWAF", ["Majdi", "Nawaf Wahaibi"]), ("MUTAZ<br>BASIL", ["Mutaz Zadjali", "Basil"]), 4, 2, "FIGHT!"),
          court(2, "B", ("AAMIR<br>OMER", ["Aamir Al Saadi", "Omer Al Rusheidi"]), ("TALAL<br>JAMAL", ["Talal Hasni", "Jamal Hasni"]), 5, 5, "TIE BREAK"),
          court(3, "C", ("HASSAN<br>QUSAI", ["Hassan Salhi", "Qusai"]), ("AMJAD<br>A10", ["amjad", "A10"]), 1, 3, "FIGHT!"),
          court(4, "D", ("HAMED<br>SULIEMAN", ["Hamed Amri", "Sulieman"]), ("ANAS<br>HAMZA", ["Anas", "Hamza"]), 0, 0, "FIGHT!")]
    return f"""
<div class="board" id="sd-wall">
  <img src="{mp.STAGE_TOP}" class="abs" style="inset:0;width:1080px;height:1920px;object-fit:cover;filter:brightness(.35) saturate(1.2)">
  <div class="abs" style="left:40px;right:40px;top:40px;z-index:20;display:flex;justify-content:space-between;align-items:center">
    <span class="mini" style="font-size:52px">SHOWDOWN</span>
    <span class="p" style="font-size:22px;text-align:right">ROUND 3<br><span class="y" style="font-size:44px;line-height:1.6">18:42</span></span></div>
  <div class="abs" style="left:40px;right:40px;top:200px;z-index:10">{''.join(cs)}</div>
  <div class="panel" style="left:40px;right:40px;top:1560px;padding:18px 26px;font:20px 'P2P',monospace;line-height:1.9">
    <span class="y">K.O.</span> HASSAN &amp; QUSAI 6-1 &nbsp; <span class="g">PERFECT</span> AAMIR &amp; OMER 6-0</div>
  <div class="abs" style="left:40px;right:40px;top:1710px;z-index:20;display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:18px">
    <div class="btn">ENTER SCORE</div><div class="btn y">START</div><div class="btn k">TABLES</div></div>
  <div class="scan"></div><div class="tag">MOCKUP · BIG SCREEN</div>
</div>"""


def ko():
    return f"""
<div class="board" id="sd-ko">
  <img src="{KO3_P}" class="abs" style="inset:0;width:1080px;height:1920px;object-fit:cover;object-position:40% 0;z-index:0">
  <div class="abs" style="inset:0;z-index:1;background:linear-gradient(rgba(10,4,30,0) 30%,rgba(10,4,30,.92) 62%)"></div>
  <div class="title p" style="top:1100px;font-size:190px">K.O.!</div>
  <div class="p" style="position:absolute;top:1370px;left:0;right:0;text-align:center;font-size:54px;z-index:20;text-shadow:5px 5px 0 #FF3B2F">MAJDI &amp; NAWAF</div>
  <div class="p" style="position:absolute;top:1470px;left:0;right:0;text-align:center;font-size:28px;z-index:20">BEAT MUTAZ &amp; BASIL · COURT 1</div>
  <div class="p y" style="position:absolute;top:1550px;left:0;right:0;text-align:center;font-size:120px;z-index:20;text-shadow:6px 6px 0 #000">6-2</div>
  <div class="p g" style="position:absolute;top:1730px;left:0;right:0;text-align:center;font-size:26px;z-index:20">TOP OF STAGE A</div>
  <div class="scan"></div><div class="tag">MOCKUP · RESULT TAKEOVER</div>
</div>"""


def start():
    pairs = [("Majdi", "Nawaf Wahaibi", "MAJDI &amp; NAWAF", True), ("Aamir Al Saadi", "Omer Al Rusheidi", "AAMIR &amp; OMER", True),
             ("Hassan Salhi", "Qusai", "HASSAN &amp; QUSAI", False), ("Talal Hasni", "Jamal Hasni", "TALAL &amp; JAMAL", True),
             ("Hamed Amri", "Sulieman", "HAMED &amp; SULIEMAN", False), ("Anas", "Hamza", "ANAS &amp; HAMZA", False)]
    rows = "".join(f'<div class="pair">{faces(a)}{faces(b)}<span class="p" style="font-size:22px;line-height:1.5">{n}</span>'
                   f'<span class="{"ok" if r else "wait"}">{"READY +2" if r else "PRESS START"}</span></div>' for a, b, n, r in pairs)
    return f"""
<div class="board" id="sd-start">
  <div class="stars"></div>
  <div class="sd" style="top:110px;font-size:72px">SHOWDOWN</div>
  <div class="title p" style="top:270px;font-size:76px">PRESS START</div>
  <div class="p c" style="position:absolute;top:410px;left:0;right:0;text-align:center;font-size:26px;z-index:20">CHECK IN BY 6:00 PM · +2 PTS EACH</div>
  <div class="panel" style="left:140px;right:140px;top:490px;text-align:center">
    <div class="p y" style="font-size:96px;text-shadow:6px 6px 0 #FF3B2F">17:12</div>
    <div class="p" style="font-size:20px;margin-top:16px">TIME LEFT FOR THE BONUS</div></div>
  <div class="panel" style="left:40px;right:40px;top:800px">
    <div class="lbl">6 OF 16 TEAMS READY</div>{rows}</div>
  <div class="p r" style="position:absolute;top:1750px;left:0;right:0;text-align:center;font-size:24px;z-index:20">TAP YOUR FACE · BOTH PLAYERS</div>
  <div class="scan"></div><div class="tag">MOCKUP · KIOSK CHECK-IN</div>
</div>"""


def bracket():
    def bk(x, y, a, b, sa, sb, won=1):
        ca, cb = ("w", "l") if won == 1 else (("l", "w") if won == 2 else ("", ""))
        sa = "" if sa is None else sa
        sb = "" if sb is None else sb
        return (f'<div class="bk" style="left:{x}px;top:{y}px"><div class="{ca}">{a}<i>{sa}</i></div>'
                f'<div class="{cb}">{b}<i>{sb}</i></div></div>')
    qx, sx, fx = 40, 390, 740
    q = [bk(qx, 400, "MAJDI/NAWAF", "TALAL/JAMAL", 6, 4), bk(qx, 640, "AAMIR/OMER", "ANAS/HAMZA", 6, 2),
         bk(qx, 1000, "HASSAN/QUSAI", "HAMED/SULI", 3, 6, 2), bk(qx, 1240, "AMJAD/A10", "MUTAZ/BASIL", 6, 5)]
    s = [bk(sx, 520, "MAJDI/NAWAF", "AAMIR/OMER", 4, 6, 2), bk(sx, 1120, "HAMED/SULI", "AMJAD/A10", 6, 3)]
    f = [bk(fx, 820, "AAMIR/OMER", "HAMED/SULI", None, None, 0)]
    lines = "".join(f'<div class="ln" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>' for x, y, w, h in [
        (340, 450, 30, 5), (340, 690, 30, 5), (365, 450, 5, 245), (365, 570, 25, 5),
        (340, 1050, 30, 5), (340, 1290, 30, 5), (365, 1050, 5, 245), (365, 1170, 25, 5),
        (690, 570, 30, 5), (690, 1170, 30, 5), (715, 570, 5, 605), (715, 870, 25, 5)])
    return f"""
<div class="board" id="sd-bracket">
  <div class="stars"></div>
  <div class="sd" style="top:110px;font-size:72px">TOURNAMENT</div>
  <div class="p c" style="position:absolute;top:230px;left:0;right:0;text-align:center;font-size:24px;z-index:20">ROUND 3 · KNOCKOUT</div>
  <div class="p y" style="position:absolute;top:320px;left:40px;font-size:20px;z-index:20">QUARTER</div>
  <div class="p y" style="position:absolute;top:320px;left:390px;font-size:20px;z-index:20">SEMI</div>
  <div class="p r" style="position:absolute;top:320px;left:740px;font-size:20px;z-index:20">FINAL BOSS</div>
  {lines}{''.join(q + s + f)}
  <div class="title p" style="top:1000px;left:740px;right:40px;text-align:center;font-size:30px;line-height:1.5">FIRST<br>TO 9</div>
  <div class="panel" style="left:40px;right:40px;top:1530px;text-align:center">
    <div class="p y" style="font-size:30px">WINNERS: 14 OMR VOUCHER EACH</div>
    <div class="p" style="font-size:20px;margin-top:16px;color:#9a8fd6">GRAND CHAMPION CROWNED ON NIGHT 10</div></div>
  <div class="scan"></div><div class="tag">MOCKUP · BRACKET</div>
</div>"""


def new():
    return f"""
<div class="board" id="sd-new">
  <div class="abs" style="inset:0;background:repeating-linear-gradient(135deg,#2a0d5c 0 40px,#1d0844 40px 80px)"></div>
  <div class="abs" style="left:0;right:0;top:150px;height:230px;z-index:5;background:#FF3B2F;border-top:8px solid #FFD400;border-bottom:8px solid #FFD400"></div>
  <div class="title p" style="top:185px;font-size:52px;color:#fff;text-shadow:5px 5px 0 #000">HERE COMES A</div>
  <div class="title p" style="top:275px;font-size:64px;text-shadow:5px 5px 0 #000">NEW CHALLENGER!</div>
  <div class="panel" style="left:190px;right:190px;top:480px;height:880px;padding:0;overflow:hidden;border-color:#FFD400">
    <img src="{px('Mustafa Bassam', 56, 700)}" style="width:100%;height:100%;object-fit:cover;object-position:center 0"></div>
  <div class="title p" style="top:1420px;font-size:80px;color:#fff">MUSTAFA</div>
  <div class="p c" style="position:absolute;top:1560px;left:0;right:0;text-align:center;font-size:26px;z-index:20">FIRST FIGHT · STAGE C</div>
  <div class="p y" style="position:absolute;top:1640px;left:0;right:0;text-align:center;font-size:26px;z-index:20">TONIGHT 5:30 PM</div>
  <div class="scan"></div><div class="tag">MOCKUP · FIRST-TIMER</div>
</div>"""


if __name__ == "__main__":
    html = ("<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + EXTRA + "</style></head><body>"
            + home() + wall() + ko() + start() + bracket() + new() + "</body></html>")
    open(os.path.join(SP, "showdown", "showdown-mock.html"), "w").write(html)
    print("wrote")
