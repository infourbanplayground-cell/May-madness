# -*- coding: utf-8 -*-
"""HEADLINERS: the kiosk (four states, shown on Disco night), the line-up poster,
the Instagram feed and the WhatsApp message. 1080x1920 except the line-up, which
is a 1080x1350 feed post. The kiosk keeps Heist's own controls: enter a score,
fix a score, check in, tables, bracket, tonight, rankings. ILLUSTRATIVE figures.

  python3.13 ops/mock-headliners-kiosk.py && node ops/render-headliners.mjs kiosk
"""
import importlib.util
import os

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("bo", os.path.join(HERE, "ops", "mock-headliners-boards.py"))
b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b)
c, short, cover, eq = b.c, b.short, b.cover, b.eq
DK, CR, OG, RD, PK, WN = "#3B0D1A", "#FFE9C2", "#FF9A1F", "#F2541B", "#D81E5B", "#7A1033"
INK = [DK, "#8C1838", "#E0482A", "#FFB23E", CR]
COURTS = [(("Hassan Salhi", "Zak"), ("Hamza", "Omer Al Rusheidi"), 5, 4), (("Aamir Al Saadi", "Nawaf Wahaibi"), ("Qusai", "Anas"), 3, 3), (("Hamed Amri", "Sulieman"), ("amjad", "Basil"), 2, 5), (("Majdi", "Talal Hasni"), ("Mutaz Zadjali", "Faris Namaani"), 0, 1)]
CSS = b.CSS + ".bt{display:flex;align-items:center;justify-content:center;text-align:center;border-radius:22px}"
disco = lambda im: c.steps(im, INK, .85)
_h = {}


def hd(n, s=132):
    if n not in _h: _h[n] = b.hd(n, disco, 260, 176)
    return f'<img src="{_h[n]}" style="width:{s}px;height:{s}px;display:block">'


def rings(cx, cy, r0, n=9, st=70):
    k = [CR, OG, RD, PK, WN]
    return "".join(f'<circle cx="{cx}" cy="{cy}" r="{r0 - i * st}" fill="{k[i % 5]}"/>' for i in range(n))


def record(s, score, lab):
    g = "".join(f'<circle cx="100" cy="100" r="{r}" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="1"/>' for r in range(56, 97, 5))
    return f'<div style="position:relative;width:{s}px;height:{s}px;flex:none"><svg class="f" viewBox="0 0 200 200"><circle cx="100" cy="100" r="98" fill="#14060B"/>{g}<path d="M100 100 L168 30 A98 98 0 0 1 190 62Z M100 100 L32 170 A98 98 0 0 1 10 138Z" fill="#fff" opacity=".13"/><circle cx="100" cy="100" r="54" fill="{lab}"/></svg><div class="a n" style="left:0;right:0;top:50%;transform:translateY(-50%);text-align:center;font:{s * .25:.0f}px/1 Shrik;color:#fff">{score}</div></div>'


def head(t, sub, right, size=170):
    return f'<svg class="a" style="left:0;top:0" width="1080" height="290" viewBox="0 0 1080 290"><rect width="1080" height="290" fill="{DK}"/>{rings(1010, 330, 310, 5, 62)}</svg><div class="a n" style="left:40px;top:30px;font:{size}px/1 Shrik;color:{CR};text-shadow:0 6px 0 {RD}">{t}</div><div class="a n" style="left:46px;top:212px;font-size:38px;color:{CR}">{sub}</div><div class="a n" style="right:40px;top:44px;font:64px/1 Shrik;color:{DK};background:{CR};border-radius:18px;padding:20px 26px 12px">{right}</div>'


def dock(on):
    tb = "".join(f'<div class="bt" style="height:104px;border-radius:0;font-size:34px;color:{DK if t == on else CR};background:{OG if t == on else "transparent"}">{t}</div>' for t in ("Tables", "Bracket", "Tonight", "Charts", "Crew"))
    return (f'<div class="a" style="left:0;right:0;bottom:0;height:292px;background:{WN}"><div class="a bt" style="left:32px;top:26px;width:480px;height:136px;background:{OG};color:{DK};font:54px/1 Shrik;padding-top:8px">Enter a score</div><div class="a bt" style="left:530px;top:26px;width:276px;height:136px;background:{CR};color:{DK};font-size:40px">Soundcheck</div><div class="a bt" style="left:824px;top:26px;width:224px;height:136px;border:4px solid {CR};color:{CR};font-size:36px;line-height:1.05">Fix a<br>score</div>'
            f'<div class="a" style="left:0;right:0;bottom:0;display:grid;grid-template-columns:repeat(5,1fr);background:{DK}">{tb}</div></div>')


def live():
    o = ""
    for i, (l, r, x, y) in enumerate(COURTS):
        t = 312 + i * 250
        f = lambda q: "".join(hd(n, 146) for n in q)
        o += (f'<div class="a" style="left:32px;right:32px;top:{t}px;height:232px;border-radius:26px;overflow:hidden;background:linear-gradient(90deg,{OG} 50%,{PK} 50%)"></div><div class="a row" style="left:46px;top:{t + 8}px">{f(l)}</div><div class="a row" style="right:46px;top:{t + 8}px">{f(r)}</div>'
              f'<div class="a n" style="left:32px;top:{t + 154}px;width:508px;padding-right:108px;height:78px;background:{WN};border-radius:0 0 0 26px;color:{CR};font-size:36px;text-align:center;line-height:76px">{short(l[0])} &amp; {short(l[1])}</div><div class="a n" style="right:32px;top:{t + 154}px;width:508px;padding-left:108px;height:78px;background:{WN};border-radius:0 0 26px 0;color:{CR};font-size:36px;text-align:center;line-height:76px">{short(r[0])} &amp; {short(r[1])}</div>'
              f'<div class="a" style="left:420px;top:{t - 4}px">{record(240, f"{x}-{y}", RD)}</div><div class="a n" style="left:480px;width:120px;top:{t + 176}px;text-align:center;font-size:25px;color:{CR}">Court {i + 1}</div>')
    nx = "".join(f'<div class="row" style="justify-content:space-between;font-size:37px;line-height:1;padding:17px 0;border-top:3px solid {DK}"><span>{x}</span><span>{y}</span></div>' for x, y in (("Court 3", "Jamal &amp; Said v Saif &amp; A10"), ("Court 1", "Khalil &amp; Mahdi v Ali &amp; Aziz")))
    return f"""<div class="board" id="hl-kiosk-live" style="background:{DK};color:{CR}">{head("Disco", "Night 2. Tap your court to add a score.", "18:42")}{o}
  <div class="a" style="left:32px;right:32px;top:1318px;height:284px;background:{CR};color:{DK};border-radius:26px;padding:26px 34px"><div class="n" style="font:56px/1 Shrik;margin-bottom:18px">Next on stage</div>{nx}</div>{dock("")}<div class="tag" style="color:#fff;bottom:2px">Mockup</div></div>"""


def score():
    def half(p, g, col, top, ink):
        keys = "".join(f'<div class="bt" style="height:148px;font:74px/1 Shrik;padding-top:10px;background:{CR if k != g else DK};color:{DK if k != g else CR}">{k}</div>' for k in range(8))
        return f'<div class="a" style="left:0;right:0;top:{top}px;height:640px;background:{col}"><div class="a row" style="left:36px;top:20px">{hd(p[0], 190)}{hd(p[1], 190)}</div><div class="a n" style="left:440px;top:78px;font:62px/1 Shrik;color:{ink}">{short(p[0])}<br>&amp; {short(p[1])}</div><div class="a" style="left:36px;right:36px;top:236px;display:grid;grid-template-columns:repeat(4,1fr);gap:18px">{keys}</div></div>'
    l, r, _, _ = COURTS[0]
    return f"""<div class="board" id="hl-kiosk-score" style="background:{DK};color:{CR}"><div class="a n" style="left:40px;top:36px;font:84px/1 Shrik">Court 1</div><div class="a bt" style="right:36px;top:28px;width:210px;height:96px;border:4px solid {CR};font-size:36px">Cancel</div>
  {half(l, 6, OG, 150, DK)}{half(r, 4, PK, 800, CR)}<div class="a" style="right:42px;top:690px">{record(222, "6-4", RD)}</div>
  <div class="a n" style="left:40px;right:40px;top:1476px;text-align:center;font-size:44px">Hassan &amp; Zak win, 6-4</div><div class="a bt" style="left:36px;right:36px;top:1556px;height:190px;background:{CR};color:{DK};font:88px/1 Shrik;padding-top:12px">Lock it in</div><div class="a n" style="left:0;right:0;top:1786px;text-align:center;font-size:35px;opacity:.8">You get 30 seconds to undo</div><div class="tag">Mockup</div></div>"""


def sound():
    ps = [("Hassan Salhi", "Zak", 2), ("Hamza", "Omer Al Rusheidi", 2), ("Aamir Al Saadi", "Nawaf Wahaibi", 1), ("Qusai", "Anas", 0), ("Hamed Amri", "Sulieman", 2), ("amjad", "Basil", 0), ("Majdi", "Talal Hasni", 2), ("Mutaz Zadjali", "Faris Namaani", 1)]
    o = ""
    for i, (p, q, k) in enumerate(ps):
        x, y = 32 + (i % 2) * 514, 640 + (i // 2) * 296
        here = lambda j: k > j
        cell = lambda n, j: f'<div style="width:216px;text-align:center"><div style="width:180px;height:176px;margin:0 auto;border-radius:22px;overflow:hidden;background:{OG if here(j) else "#6B3340"};{"" if here(j) else "filter:grayscale(.85) brightness(.8);"}position:relative"><div style="margin:4px 2px">{hd(n, 176)}</div></div><div class="n" style="font-size:34px;margin-top:8px">{short(n)}</div><div style="font-size:28px;color:{OG if here(j) else "#D9A7B0"}">{"Here, +2" if here(j) else "Tap in"}</div></div>'
        o += f'<div class="a row" style="left:{x}px;top:{y}px;width:502px;height:280px;border-radius:26px;background:{WN};justify-content:space-around;padding-top:6px">{cell(p, 0)}{cell(q, 1)}</div>'
    return f"""<div class="board" id="hl-kiosk-soundcheck" style="background:{DK};color:{CR}">{head("Soundcheck", "Tap your face when you arrive", "17:47", 112)}
  <div class="a row" style="left:32px;right:32px;top:316px;height:292px;background:{CR};color:{DK};border-radius:26px;padding:0 44px;justify-content:space-between"><div><div style="font:150px/1 Shrik;color:{RD}">12:40</div><div style="font-size:39px;margin-top:-8px">left to earn 2 points</div></div>{record(236, "10", PK)}<div style="font-size:42px;line-height:1.1;width:190px">of 16 players are here</div></div>{o}<div class="a n" style="left:0;right:0;top:1836px;text-align:center;font-size:36px">Doors close on the bonus at 6 PM</div><div class="tag">Mockup</div></div>"""


def single():
    p = c.pair("Hassan Salhi", "Zak", (330, 390, 350), (700, 420, 310))
    a = (f'<div class="cv" style="transform:scale(.9);transform-origin:0 0;position:absolute;left:90px;top:330px;width:1000px;height:1000px;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,.45)"><svg class="f" viewBox="0 0 1000 1000"><rect width="1000" height="1000" fill="{DK}"/>{rings(500, 420, 760, 11, 66)}</svg>{c.img(c.steps(p, INK, .85))}'
         f'<div class="f" style="background:linear-gradient(transparent 62%,{DK} 88%)"></div><div class="t n" style="position:absolute;left:0;right:0;top:712px;text-align:center;font:196px/1 Shrik;color:{CR};text-shadow:0 6px 0 {OG},0 12px 0 {RD},0 18px 0 {PK}">Six Four</div></div>')
    return f"""<div class="board" id="hl-kiosk-single" style="background:{RD};color:{CR}"><svg class="f" viewBox="0 0 1080 1920">{rings(540, 780, 1330, 19, 72)}</svg><div class="a n" style="left:0;right:0;top:92px;text-align:center;font:170px/1 Shrik;text-shadow:0 8px 0 {DK}">New single</div>{a}
  <div class="a" style="left:40px;right:40px;top:1330px;background:{DK};border-radius:30px;padding:44px 40px 36px;text-align:center"><div class="n" style="font:112px/1 Shrik">Hassan &amp; Zak</div><div class="n" style="font-size:46px;margin-top:16px">beat Hamza &amp; Omer, 6-4</div><div class="n" style="font-size:46px;color:{OG};margin-top:12px">Up to first in Group A</div></div><div class="a n" style="left:0;right:0;top:1740px;text-align:center"><span style="background:{CR};color:{DK};border-radius:20px;font-size:42px;padding:22px 40px;display:inline-block">Find it on your phone to share</span></div><div class="tag">Mockup, result invented</div></div>"""


def lineup():
    rows = [(150, ["Qusai & Anas"]), (106, ["Hassan & Zak"]), (92, ["Aamir & Nawaf"]), (58, ["Hamza & Omer", "Majdi & Talal"]), (56, ["Hamed & Sulieman", "Amjad & Basil"]), (44, ["Mutaz & Faris", "Jamal & Said", "Saif & A10"]), (35, ["Khalil & Mahdi", "Ali & Aziz", "Eathar & Hmod"]), (35, ["Ghassan & Siyabi", "KB7 & Wathab", "Muatasim & Yahya"])]
    o = "".join(f'<div class="n" style="font:{s}px/1.17 Shrik;color:{[CR, OG][i % 2]}">{f" <span style=color:{PK}>●</span> ".join(x.replace("&", "&amp;") for x in r)}</div>' for i, (s, r) in enumerate(rows))
    return f"""<div class="board" id="hl-lineup" style="height:1350px;background:{DK};color:{CR}"><svg class="f" viewBox="0 0 1080 1350">{rings(540, 60, 520, 5, 56)}</svg><div class="a" style="left:165px;top:52px;filter:drop-shadow(0 7px 0 {DK})">{eq(CR, 150, 750)}</div><div class="a n" style="left:0;right:0;top:226px;text-align:center;font:150px/1 Shrik;color:{CR};text-shadow:0 7px 0 {DK}">Disco</div>
  <div class="a" style="left:0;right:0;top:546px;text-align:center">{o}</div><div class="a row" style="left:44px;right:44px;bottom:38px;justify-content:space-between;font-size:36px"><span>Wednesday 6 January</span><span>Al Hail North</span></div></div>"""


def insta(tile):
    tl = lambda bgc, body: f'<div style="position:relative;width:326px;height:408px;background:{bgc};overflow:hidden">{body}</div>'
    pic = lambda f, st="": f'<img src="{c.b64(Image.open(os.path.join(c.V11, "headliners", f)).convert("RGB").resize((420, 420 * Image.open(os.path.join(c.V11, "headliners", f)).height // Image.open(os.path.join(c.V11, "headliners", f)).width)), "JPEG", quality=90)}" style="position:absolute;width:326px;{st}">'
    cov = lambda i, bgc: tl(bgc, f'<div style="margin-top:41px">{cover(i, 326)}</div>')
    dark = lambda i, tx: tl("#0B0B0C", f'<div style="filter:brightness(0) drop-shadow(0 0 1px #777);opacity:.9"></div><div style="position:absolute;left:24px;right:24px;top:28px;font:700 54px/1 Fam;letter-spacing:-.03em;color:#F1F2F4">{tx}</div><div style="position:absolute;right:20px;bottom:0;font:250px/1 Anton;color:{b.OR}">?</div>')
    fm = lambda t, f, bgc, col: tl(bgc, f'<div class="n" style="position:absolute;left:0;right:0;top:50%;transform:translateY(-58%) rotate(-7deg);text-align:center;font:{f};color:{col}">{t}</div><div class="n" style="position:absolute;left:0;right:0;bottom:22px;text-align:center;font-size:27px;color:{col}">Tomorrow night</div>')
    g = [dark(0, "Night 3 is coming"), tl("#F1F2F4", pic("hl-charts.png", "top:-20px;")), cov(1, "#3B0D1A"), tl(DK, pic("hl-lineup.png")), fm("Disco", "104px Shrik", RD, CR), cov(0, "#E1261C"), tl("#E9E3D2", pic("hl-live-rock.png", "top:-60px;")), fm("Rock", "150px Protest", "#E1261C", "#0C0B0A"), tl("#F1F2F4", f'<div style="position:absolute;left:14px;top:40px">{eq("#0B0B0C", 250, 298)}</div><div style="position:absolute;left:16px;bottom:22px;font-size:32px;font-weight:700;line-height:1.05">4 January<br>Al Hail North</div>')]
    return f"""<div class="board" id="hl-insta" style="background:#fff;color:#0B0B0C"><div class="a row" style="left:40px;right:40px;top:60px"><div style="width:190px;height:190px;border-radius:50%;background:{b.OR};position:relative;overflow:hidden"><div style="position:absolute;left:28px;top:54px">{eq("#0B0B0C", 74, 134)}</div></div><div style="margin-left:36px"><div style="font-size:54px;font-weight:700">Urban Playground</div><div style="font-size:35px;margin-top:8px;color:#55585F">HEADLINERS. Ten nights, ten sounds.</div></div></div>
  <div class="a" style="left:40px;right:40px;top:300px;display:grid;grid-template-columns:repeat(3,1fr);gap:11px">{"".join(g)}</div><div class="a" style="left:40px;right:40px;top:1586px;font-size:38px;line-height:1.3;font-weight:700"><div style="border-top:4px solid #0B0B0C;padding-top:22px">Each night, the same four posts:</div><div style="font-weight:500">1. The genre reveal, the day before<br>2. The line-up poster, that afternoon<br>3. Night clips and the champions' album<br>4. The Charts, the morning after</div></div><div class="tag">Mockup</div></div>"""


def wapp():
    li = "<br>".join(f"{i}. {t}" for i, t in enumerate(["Hassan &amp; Zak", "Qusai &amp; Anas", "Aamir &amp; Nawaf", "", ""], 1))
    im = c.b64(Image.open(os.path.join(c.V11, "headliners", "hl-lineup.png")).convert("RGB").crop((0, 0, 1080, 460)), "JPEG", quality=90)
    bub = lambda t, top, w=850, bg="#fff": f'<div class="a" style="left:44px;top:{top}px;width:{w}px;background:{bg};border-radius:8px 34px 34px 34px;padding:22px;box-shadow:0 3px 6px rgba(0,0,0,.14);color:#15191C;font-size:36px;line-height:1.32;font-weight:500">{t}</div>'
    return f"""<div class="board" id="hl-whatsapp" style="background:#E9E1D6;color:#15191C"><div class="a row" style="left:0;right:0;top:0;height:150px;background:#0C5C4E;color:#fff;padding:0 40px"><div style="width:96px;height:96px;border-radius:50%;background:{b.OR};margin-right:28px"></div><div style="font-size:46px;font-weight:700">Urban Playground</div></div>
  {bub(f'<img src="{im}" style="display:block;width:806px;border-radius:14px"><div style="background:#F1F2F4;border-radius:0 0 14px 14px;margin-top:-6px;padding:18px 22px;font-size:33px;line-height:1.25"><b>HEADLINERS, night 2: Disco</b><br>Win the night and you are on the cover.</div><div style="padding:22px 8px 4px"><b>🪩 NIGHT 2 IS DISCO</b><br><br>Wed 6 Jan, 5:30 PM<br>7 OMR per player<br>Win it: your own album cover and a 14 OMR voucher each<br>Soundcheck by 6 PM: +2 points<br><br><b>Send your names and your walk-out song</b><br>{li}<br><br><b>13 of 16 spots left</b></div>', 190)}
  {bub('<b>💿 OUT NOW: Golden Point</b><br>by Omer &amp; Jamal<br>All 16 singles are up. Find yours and share it.', 1520)}<div class="tag">Mockup</div></div>"""


if __name__ == "__main__":
    import sys
    fs = [lineup] if sys.argv[1:] == ["lineup"] else [live, score, sound, single, lineup, lambda: insta(0), wapp]
    open(os.path.join(c.SP, "headliners-kiosk.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>" + "".join(f() for f in fs) + b.FIT)
    print("kiosk written")
