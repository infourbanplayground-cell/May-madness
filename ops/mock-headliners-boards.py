# -*- coding: utf-8 -*-
"""HEADLINERS (Vol.11 proposal) — six 1080x1920 screens built on the ten covers.

The wordmark is an EQUALISER: ten letters, each stretched to its own level (it
can move with the music). The big screen is shown twice, on Rock night and on
Khaliji night, because changing completely every night is the point. The album
post's track list is the champions' own road to the title, scores set as track
lengths. Everything on these screens is ILLUSTRATIVE.

  python3.13 ops/mock-headliners-covers.py && node ops/render-headliners.mjs covers
  python3.13 ops/mock-headliners-boards.py && node ops/render-headliners.mjs boards
"""
import base64
import importlib.util
import os

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("cov", os.path.join(HERE, "ops", "mock-headliners-covers.py"))
c = importlib.util.module_from_spec(_s); _s.loader.exec_module(c)
short, NIGHTS = c.short, c.NIGHTS
CD = os.path.join(c.V11, "headliners", "covers")
OR = "#FF4A14"


def cover(i, w):
    im = Image.open(os.path.join(CD, f"c{i + 1}.jpg")).resize((min(1000, int(w * 1.3)),) * 2, Image.LANCZOS)
    return f'<img src="{c.b64(im, "JPEG", quality=90)}" style="display:block;width:{w}px;height:{w}px">'


def hd(n, treat, s=300, hh=196):
    q = Image.new("RGBA", (s, s), (0, 0, 0, 0)); c.place(q, n, s / 2, s * .50, hh)
    return c.b64(treat(q), "WEBP", quality=90)


def eq(col, h, w=1000, lv=(.62, .86, .70, 1, .78, .54, .92, .66, 1, .74)):
    """HEADLINERS in Anton, each letter scaled to its own level from a common baseline."""
    word = "HEADLINERS"
    ls = "".join(f'<span style="display:inline-block;transform-origin:50% 100%;transform:scaleY({v})">{x}</span>' for x, v in zip(word, lv))
    # Anton cap height is .73em at scale 1; squeeze the width to fit after setting the height
    return f'<div class="eq" data-bleed data-w="{w}" style="position:absolute;height:{h}px;width:{w}px;color:{col}"><div class="eqi" style="position:absolute;left:0;bottom:0;transform-origin:0 100%;font:{h / .86:.0f}px/.86 Anton;white-space:nowrap">{ls}</div></div>'


CSS = c.fonts() + f"""*{{margin:0;padding:0;box-sizing:border-box}}body{{background:#000}}
.board{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'Fam';font-weight:600}}.a{{position:absolute}}.row{{display:flex;align-items:center}}
.f{{position:absolute;inset:0;width:100%;height:100%}}.tag{{position:absolute;right:26px;bottom:14px;font-size:17px;opacity:.55;z-index:90}}.n{{white-space:nowrap}}"""
FIT = """<script>document.fonts.ready.then(async()=>{await Promise.all([...document.fonts].map(f=>f.load()));for(const e of document.querySelectorAll('.eq')){const i=e.firstElementChild;i.style.transform='scaleX('+(+e.dataset.w/i.scrollWidth)+')'}});</script>"""


def tour():
    cells = ""
    for i, (g, t, _, d) in enumerate(NIGHTS):
        k = i if i < 9 else 10
        x, y = 40 + (k % 3) * 340, 440 + (k // 3) * 362
        cells += f'<div class="a" style="left:{x}px;top:{y}px;width:320px">{cover(i, 320)}<div class="row" style="justify-content:space-between;font-size:25px;margin-top:5px"><span style="font-weight:700">{g}</span><span>{d[4:]}</span></div></div>'
    side = "font-weight:700;font-size:39px;line-height:1.04;letter-spacing:-.02em"
    return f"""<div class="board" id="hl-tour" style="background:#F1F2F4;color:#0B0B0C">
  <div class="a" style="left:40px;top:36px">{eq("#0B0B0C", 300)}</div>
  <div class="a row" style="left:40px;right:40px;top:352px;justify-content:space-between;font-size:38px;font-weight:700;letter-spacing:-.02em"><span>Ten nights. Ten sounds. Ten albums.</span><span style="color:{OR}">Vol.11</span></div>
  {cells}
  <div class="a" style="left:40px;top:1526px;width:320px;height:320px;background:{OR};padding:24px;{side}">Win the night and you are on the cover.</div>
  <div class="a" style="left:720px;top:1526px;width:320px;height:320px;background:#0B0B0C;color:#F1F2F4;padding:24px;{side}">Mondays and Wednesdays<br><br>4 January to 3 February</div>
  <div class="tag" style="bottom:8px">Mockup</div></div>"""


def album():
    tr = [("Group stage", "3 wins"), ("Quarter-final", "6:4"), ("Semi-final", "7:6"), ("The final", "9:5")]
    li = "".join(f'<div class="row" style="padding:28px 0;border-top:5px solid #2A0A2E;font:46px/1 Shrik"><span style="width:76px">{i + 1}</span><span style="flex:1">{a}</span><span>{b}</span></div>' for i, (a, b) in enumerate(tr))
    grooves = "".join(f'<circle cx="400" cy="400" r="{r}" fill="none" stroke="#fff" stroke-opacity="{.05 if r % 4 else .13}" stroke-width="2"/>' for r in range(160, 396, 9))
    return f"""<div class="board" id="hl-album" style="background:#FF5A1F;color:#2A0A2E">
  <div class="a" style="left:60px;top:66px;font:138px/.86 Shrik;color:#FFF0CF;text-shadow:0 8px 0 #2A0A2E">Out now</div>
  <div class="a" style="right:60px;top:92px;text-align:right;font-size:34px;line-height:1.12;font-weight:700">Night 8, Funk<br>Your champions</div>
  <div class="a" style="right:-150px;top:290px;width:800px;height:800px"><svg viewBox="0 0 800 800" class="f"><circle cx="400" cy="400" r="398" fill="#120610"/>{grooves}<path d="M400 400 L720 160 A400 400 0 0 1 790 330Z M400 400 L80 640 A400 400 0 0 1 10 470Z" fill="#fff" opacity=".10"/><circle cx="400" cy="400" r="146" fill="#E61E6E"/><circle cx="400" cy="400" r="16" fill="#FF5A1F"/></svg></div>
  <div class="a" style="left:60px;top:266px;box-shadow:22px 22px 0 #2A0A2E">{cover(7, 850)}</div>
  <div class="a" style="left:60px;right:60px;top:1190px"><div class="row" style="justify-content:space-between;align-items:flex-end;margin-bottom:22px"><div style="font:92px/.9 Shrik;color:#FFF0CF;text-shadow:0 6px 0 #2A0A2E">Hamza &amp; Saif</div></div>{li}</div>
  <div class="a row" style="left:60px;right:60px;bottom:60px;justify-content:space-between;font-size:33px;font-weight:700"><span>14 OMR voucher each</span><span>Album 8 of 10</span></div>
  <div class="tag">Mockup, result invented</div></div>"""


COURTS = [(("Hassan Salhi", "Zak"), ("Hamza", "Omer Al Rusheidi"), 5, 4), (("Aamir Al Saadi", "Nawaf Wahaibi"), ("Qusai", "Anas"), 3, 3),
          (("Hamed Amri", "Sulieman"), ("amjad", "Basil"), 2, 5), (("Majdi", "Talal Hasni"), ("Mutaz Zadjali", "Faris Namaani"), 0, 1)]


def rock():
    ht = lambda im: c.halftone(im, 4, "#0C0B0A", 32, .72, "#E9E3D2")
    out = ""
    for i, (l, r, x, y) in enumerate(COURTS):
        t = 356 + i * 306
        def side(p, rt):
            f = "".join(f'<img src="{hd(n, ht, 300, 210)}" style="width:226px;height:226px;margin-{"left" if j else "right"}:-24px">' for j, n in enumerate(p))
            return (f'<div class="a" style="{"right" if rt else "left"}:26px;top:0;width:404px;height:226px;overflow:hidden">{f}</div>'
                    f'<div class="a n" style="{"right" if rt else "left"}:26px;top:220px;width:404px;text-align:center;font:33px/1 Marker;background:#0C0B0A;color:#E9E3D2;padding:9px 0 11px;transform:rotate({-1.2 if (i + rt) % 2 else 1.1}deg)">{short(p[0])} &amp; {short(p[1])}</div>')
        out += (f'<div class="a" style="left:0;right:0;top:{t}px;height:290px">{side(l, 0)}{side(r, 1)}'
                f'<div class="a n" style="left:430px;right:430px;top:14px;text-align:center;font:44px/1 Marker">Court {i + 1}</div><div class="a n" style="left:380px;right:380px;top:58px;text-align:center;font:186px/1 Protest;color:#E1261C;text-shadow:5px 5px 0 #0C0B0A">{x}-{y}</div></div>')
    slabs = "".join(f'<path d="M-40 {y} L1120 {y - 70} L1120 {y + 40} L-40 {y + 130}Z" fill="#E1261C"/>' for y in (60, 170, 1640, 1770, 1880))
    return f"""<div class="board" id="hl-live-rock" style="background:#E9E3D2;color:#0C0B0A"><svg class="f" viewBox="0 0 1080 1920"><filter id="rgh"><feTurbulence baseFrequency=".03 .11" numOctaves="3" seed="8"/><feDisplacementMap in="SourceGraphic" scale="64"/></filter><g filter="url(#rgh)">{slabs}</g></svg>
  <div class="a" style="left:36px;top:24px;font:290px/.9 Protest;color:#0C0B0A;transform:rotate(-3deg);text-shadow:6px 6px 0 #E9E3D2">Rock</div>
  <div class="a" style="right:44px;top:86px;text-align:right;font:50px/1.12 Marker;color:#0C0B0A"><span style="background:#E9E3D2;padding:0 14px">Night one</span><br><span style="background:#E9E3D2;padding:0 14px">Four stages</span></div>{out}
  <div class="a" style="left:0;right:0;top:1588px;text-align:center;z-index:3;font:58px/1 Marker"><span style="background:#0C0B0A;color:#E9E3D2;padding:12px 30px;display:inline-block;transform:rotate(-1.5deg)">Up next, court 3</span></div>
  <div class="a n" style="left:0;right:0;top:1668px;text-align:center;font:138px/1 Protest;color:#0C0B0A;text-shadow:5px 5px 0 #E9E3D2">Jamal &amp; Said</div>
  <div class="a n" style="left:0;right:0;top:1834px;text-align:center;font:44px/1 Marker;color:#E9E3D2"><span style="background:#0C0B0A;padding:6px 18px">v Saif &amp; A10</span></div>
  <div class="tag">Mockup, scores invented</div></div>"""


def khaliji():
    warm = lambda im: im
    AR = "٠١٢٣٤٥٦٧٨٩"
    lab = ["#E08A1E", "#A3161A", "#0E8379", "#2B3F8C"]
    out = ""
    for i, (l, r, x, y) in enumerate(COURTS):
        px, py = 36 + (i % 2) * 514, 470 + (i // 2) * 560
        def reel(cx, g):
            rr = 30 + g * 7
            sp = "".join(f'<rect x="{cx - 4}" y="250" width="8" height="13" fill="#F4E6C3" transform="rotate({a} {cx} 272)"/>' for a in range(0, 360, 60))
            return f'<circle cx="{cx}" cy="272" r="{rr}" fill="#3A1E12"/><circle cx="{cx}" cy="272" r="25" fill="#15110F" stroke="#F4E6C3" stroke-width="4"/>{sp}'
        heads = "".join(f'<img src="{hd(n, warm, 300, 226)}" class="a" style="left:{q}px;top:{44}px;width:126px;height:126px">' for n, q in zip((*l, *r), (14, 112, 254, 352)))
        out += f"""<div class="a" style="left:{px}px;top:{py}px;width:494px;height:520px"><div class="a" style="left:0;top:-74px;width:494px;height:170px">{heads}</div><svg class="a" style="left:0;top:92px" width="494" height="400" viewBox="0 0 494 400">
          <rect x="3" y="10" width="488" height="386" rx="22" fill="#063E3A"/><rect width="494" height="386" rx="22" fill="#15110F"/><rect x="5" y="5" width="484" height="376" rx="18" fill="none" stroke="#5B4B3E" stroke-width="2"/>
          <rect x="26" y="76" width="442" height="244" rx="10" fill="#F4E6C3"/><rect x="26" y="146" width="442" height="16" fill="{lab[i]}"/><rect x="26" y="168" width="442" height="7" fill="{lab[(i + 1) % 4]}"/>
          <rect x="66" y="196" width="362" height="112" rx="56" fill="#15110F"/><clipPath id="w{i}"><rect x="70" y="200" width="354" height="104" rx="52"/></clipPath><g clip-path="url(#w{i})" transform="translate(0 -20)">{reel(132, x)}{reel(362, y)}</g>
          <path d="M96 386 L118 338 H376 L398 386Z" fill="#2B231E"/><circle cx="26" cy="26" r="7" fill="#5B4B3E"/><circle cx="468" cy="26" r="7" fill="#5B4B3E"/><circle cx="26" cy="360" r="7" fill="#5B4B3E"/><circle cx="468" cy="360" r="7" fill="#5B4B3E"/></svg>
          <div class="a row n" style="left:42px;right:42px;top:176px;justify-content:space-between;font-size:24px;font-weight:700;color:#15110F"><span>{short(l[0])} &amp; {short(l[1])}</span><span>{short(r[0])} &amp; {short(r[1])}</span></div>
          <div class="a n" style="left:170px;right:170px;top:299px;text-align:center;font:92px/1 Lalezar;color:#FFE14D">{x}:{y}</div>
          <div class="a n" style="left:0;right:0;top:436px;text-align:center;font:38px/1 Lalezar;color:#FFE14D">ملعب {AR[i + 1]}</div></div>"""
    return f"""<div class="board" id="hl-live-khaliji" style="background:radial-gradient(90% 60% at 50% 30%,#FFCB86,#F08E4B 34%,#0E8379 92%);color:#fff">
  <svg class="a" style="left:0;top:0" viewBox="0 0 1000 96" width="1080" height="104">{c.sadu(0)}</svg><svg class="a" style="left:0;bottom:0" viewBox="0 0 1000 96" width="1080" height="104">{c.sadu(0)}</svg>
  <div class="a n" style="left:0;right:0;top:128px;text-align:center;font:206px/1 Lalezar;color:#FFE14D;-webkit-text-stroke:18px #A3161A;paint-order:stroke fill;filter:drop-shadow(0 8px 0 rgba(0,0,0,.3))">ليلة خليجية</div>
  <div class="a n" style="left:0;right:0;top:338px;text-align:center;font-size:40px;font-weight:700;color:#5A1010">Night 4, Khaliji</div>{out}
  <div class="a" style="left:36px;right:36px;top:1596px;height:180px;background:#A3161A;border:6px solid #FFE14D;border-radius:20px;text-align:center;padding-top:20px"><div class="n" style="font:44px/1 Lalezar;color:#FFE14D">الأغنية القادمة</div><div class="n" style="font-size:52px;font-weight:700;margin-top:14px">Jamal &amp; Said v Saif &amp; A10</div></div>
  <div class="tag" style="bottom:110px">Mockup, scores invented</div></div>"""


def charts():
    rows = [("Aamir Al Saadi", 58, 2, 3), ("Hamza", 55, 6, 5), ("Hassan Salhi", 51, -2, 1), ("Majdi", 44, 3, 7), ("Hamed Amri", 41, -1, 2), ("Jamal Hasni", 37, 0, 6), ("Nawaf Wahaibi", 33, None, 1)]
    out = ""
    for i, (n, p, m, w) in enumerate(rows):
        mv = "New" if m is None else ("=" if m == 0 else f"{'▲' if m > 0 else '▼'} {abs(m)}")
        col = OR if m is None or m > 0 else ("#0B0B0C" if m == 0 else "#7A7D84")
        out += (f'<div class="row" style="height:113px;border-top:4px solid #0B0B0C"><div style="width:120px;font:86px/1 Anton">{i + 2}</div><div style="width:120px;font-size:34px;font-weight:700;color:{col}">{mv}</div>'
                f'<div style="width:104px;height:104px;background:#0B0B0C;margin-right:26px;overflow:hidden"><img src="{hd(n, lambda im: c.duo(im, "#0B0B0C", "#F1F2F4", .8), 300, 230)}" style="width:104px;height:104px;display:block"></div><div style="flex:1;font-size:46px;font-weight:700;letter-spacing:-.02em">{short(n)}</div><div style="font:66px/1 Anton">{p}</div></div>')
    q = Image.new("RGBA", (1000, 900), (0, 0, 0, 0)); c.place(q, "Qusai", 640, 430, 500)
    top = c.b64(c.halftone(q, 7, "#0B0B0C", 30, .8), "WEBP", quality=92)
    return f"""<div class="board" id="hl-charts" style="background:#F1F2F4;color:#0B0B0C"><div class="a" style="left:0;right:0;top:0;height:972px;background:{OR};overflow:hidden">
    <div class="a" data-bleed style="left:30px;top:196px;font:860px/.86 Anton">1</div><img class="a" src="{top}" style="left:80px;top:80px;width:1000px"></div>
  <div class="a n" style="left:40px;top:34px;font:118px/1 Anton">The charts</div><div class="a" style="right:40px;top:56px;text-align:right;font-size:36px;line-height:1.1;font-weight:700">After night 6<br>of 10</div>
  <div class="a row" style="left:0;right:0;top:826px;height:146px;background:#0B0B0C;color:#F1F2F4;padding:0 40px;justify-content:space-between"><div><div style="font:92px/1 Anton">Qusai</div></div><div style="font-size:35px;line-height:1.14;font-weight:700">Two weeks<br>at number one</div><div style="font:104px/1 Anton;color:{OR}">64</div></div>
  <div class="a" style="left:40px;right:40px;top:982px">{out}</div>
  <div class="a" style="left:40px;top:1800px;right:40px;border-top:4px solid #0B0B0C;padding-top:16px;font-size:33px;font-weight:700">Highest climber: Hamza, up six places</div>
  <div class="tag">Mockup, figures invented</div></div>"""


def phone():
    q = Image.new("RGBA", (1000, 900), (0, 0, 0, 0)); c.place(q, "Majdi", 560, 430, 430)
    pic = c.b64(c.steps(q, ["#160B52", "#5B2BD1", "#FF3E8A", "#FFD23F", "#FFF7D6"], .85), "WEBP", quality=92)
    bars = "".join(f'<rect x="{i * 15.6:.1f}" y="{60 - h / 2:.1f}" width="9" height="{h:.1f}" rx="4" fill="{"#0B0B0C" if i < 41 else "#B9BCC4"}"/>' for i, h in enumerate([14 + 96 * abs(__import__("math").sin(i * .61) * __import__("math").cos(i * .23 + 1)) for i in range(64)]))
    alb = "".join(f'<div>{cover(i, 230)}<div style="font-size:26px;font-weight:700;margin-top:6px">{NIGHTS[i][0]}</div></div>' for i in (5, 4, 3, 2))
    return f"""<div class="board" id="hl-phone" style="background:#F1F2F4;color:#0B0B0C"><div class="a" style="left:0;right:0;top:0;height:850px;background:#23D5C6;overflow:hidden"><img class="a" src="{pic}" style="left:40px;top:20px;width:1040px"></div>
  <div class="a" style="left:40px;top:40px">{eq("#0B0B0C", 92, 330)}</div>
  <div class="a n" style="left:40px;top:560px;font:250px/1 Bagel;color:#fff;-webkit-text-stroke:30px #160B52;paint-order:stroke fill">Majdi</div>
  <div class="a row" style="left:40px;right:40px;top:878px;justify-content:space-between;font-weight:700;font-size:40px;letter-spacing:-.02em"><span>Number 5 in the charts</span><span style="color:{OR}">▲ 3</span></div>
  <svg class="a" style="left:40px;top:934px" width="1000" height="120" viewBox="0 0 998 120">{bars}</svg>
  <div class="a row" style="left:40px;right:40px;top:1058px;justify-content:space-between;font-size:31px"><span>44 points</span><span>7 to number four</span></div>
  <div class="a" style="left:40px;right:40px;top:1132px;height:306px;background:#FF3E8A;color:#160B52;-webkit-mask:radial-gradient(circle 24px at 740px 0,transparent 98%,#000) top/100% 51% no-repeat,radial-gradient(circle 24px at 740px 100%,transparent 98%,#000) bottom/100% 51% no-repeat">
    <div class="a" style="left:34px;top:24px;font-size:33px;font-weight:700">Next show</div><div class="a n" style="left:32px;top:60px;font:104px/1.05 Bagel;color:#fff">Pop night</div><div class="a" style="left:34px;top:182px;font-size:36px;line-height:1.16;font-weight:700">Monday 25 January<br>Soundcheck by 6 PM: +2</div>
    <div class="a" style="left:738px;top:36px;bottom:36px;border-left:5px dashed #160B52"></div><div class="a" style="left:768px;top:42px;width:204px;height:222px;background:#160B52;color:#fff;text-align:center;font-weight:700;font-size:38px;line-height:1.06;padding-top:70px">Get my<br>ticket</div></div>
  <div class="a n" style="left:40px;top:1470px;font:60px/1 Anton">The albums</div><div class="a" data-bleed style="left:40px;top:1548px;display:flex;gap:24px">{alb}</div>
  <div class="tag">Mockup, figures invented</div></div>"""


if __name__ == "__main__":
    h = "".join(f() for f in (tour, album, rock, khaliji, charts, phone))
    open(os.path.join(c.SP, "headliners-boards.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{h}{FIT}")
    print("boards written")
