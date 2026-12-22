# -*- coding: utf-8 -*-
"""NOW SHOWING — ten film posters, one genre a night, the champions as the stars.
Proposal mockup (owner, 22 Dec 2026: "mock up now showing and destinations").
Genre conventions only: every title is ours and no real film, studio, star or
rating mark is quoted. Built with the print processes in mock-headliners-covers.py.

  python3.13 ops/mock-posters.py && node ops/render-headliners.mjs posters
"""
import importlib.util
import math
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("cov", os.path.join(HERE, "ops", "mock-headliners-covers.py"))
c = importlib.util.module_from_spec(_s); _s.loader.exec_module(c)
W, H = 800, 1200
XF = {"Rye": "Rye", "Anto": "Antonio", "Bang": "Bangers", "Lime": "Limelight", "Wet": "RubikWetPaint", "Cinz": "Cinzel", "Bowl": "BowlbyOne", "Right": "Righteous", "Flap": "B612Mono"}


def fonts():
    import base64
    o = c.fonts()
    for f, n in XF.items():
        d = base64.b64encode(open(os.path.join(c.V11, "fonts", n + "-latin.woff2"), "rb").read()).decode()
        o += f"@font-face{{font-family:'{f}';font-weight:100 900;src:url(data:font/woff2;base64,{d}) format('woff2')}}"
    return o + c.forts.face_css()          # Rakkas, Barlow


FILMS = [("Western", "Dust on the Glass", ("Hassan Salhi", "Mutaz Zadjali")), ("Kung fu", "Flying Racket", ("Zak", "Faris Namaani")), ("Spy", "The Golden Point Affair", ("Hamed Amri", "Qusai")),
         ("Horror", "Don't Open the Cage", ("Nawaf Wahaibi", "Saif Bahlani")), ("Sci-fi", "Zero Gravity Lob", ("Aamir Al Saadi", "Hamza")), ("Noir", "The Third Set", ("Majdi", "Basil")),
         ("Egyptian classic", "ليلة في النادي", ("Talal Hasni", "amjad")), ("Superhero", "Captain Bandeja", ("Anas", "A10")), ("Monster", "The Ball That Ate Muscat", ("Jamal Hasni", "Omer Al Rusheidi")), ("The finale", "The Last Set", ("Sulieman", "Said Habsi"))]
short = c.short


def art(*ps):
    q = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for p in ps:
        c.place(q, *p)
    return q


def cut(im, y, soft=90):
    """Dissolve a figure below y, so it can sit on flat colour or type."""
    a = np.asarray(im).copy(); yy = np.arange(im.height)[:, None]
    a[..., 3] = (a[..., 3] * np.clip((y - yy) / soft, 0, 1)).astype("uint8")
    return Image.fromarray(a)


T, img = c.T, c.img
SV = lambda s: f'<svg class="f" viewBox="0 0 800 1200">{s}</svg>'
BG = lambda b: f'<div class="f" style="background:{b}"></div>'


def credits(i, col, y=1108):
    g, t, (a, b) = FILMS[i]
    f = lambda n: n.upper()
    return (f'<div class="t" style="left:0;right:0;top:{y}px;text-align:center;white-space:nowrap;font:400 23px/1.3 Anto;color:{col};letter-spacing:.01em">URBAN PLAYGROUND PRESENTS <b>{f(a)}</b> AND <b>{f(b)}</b> IN A FILM ABOUT THE FINAL<br>FILMED AT <b>AL HAIL NORTH</b> · FOUR COURTS · ONE NIGHT ONLY</div>')


def western():
    p = art(("Mutaz Zadjali", 555, 470, 250, False), ("Hassan Salhi", 270, 440, 310))
    mesa = '<path d="M0 760 L60 700 L60 640 L170 640 L176 700 L300 740 L520 730 L560 610 L690 610 L700 690 L800 720 V1200 H0Z" fill="#6B1E12"/><path d="M0 860 Q400 800 800 850 V1200 H0Z" fill="#3A0F0B"/>'
    return (BG("#E4572B") + SV('<circle cx="400" cy="430" r="330" fill="#F7B23B"/><circle cx="400" cy="430" r="250" fill="#FBE3A6"/>' + mesa) + img(cut(c.steps(p, ["#260907", "#7A2415", "#D9622B", "#F7B23B", "#FBE9BE"], .85), 900, 160))
            + T("Dust<br>on the glass", "left:0;right:0;top:842px;text-align:center;font:104px/1.06 Rye;color:#FBE3A6") + T("They had one bullet left. It was a lob.", "left:0;right:0;top:46px;text-align:center;font:29px Rye;color:#3A0F0B") + credits(0, "#F7B23B"))


def kungfu():
    p = art(("Zak", 300, 400, 230), ("Faris Namaani", 480, 640, 240))
    rays = "".join(f'<path d="M400 520 L{400 + 1500 * math.cos(math.radians(a)):.0f} {520 + 1500 * math.sin(math.radians(a)):.0f} L{400 + 1500 * math.cos(math.radians(a + 6)):.0f} {520 + 1500 * math.sin(math.radians(a + 6)):.0f}Z" fill="#F28A00"/>' for a in range(0, 360, 12))
    return (BG("#FFC400") + SV(rays) + img(c.sil(p, "#C4161C"), "transform:translate(-26px,16px)") + img(c.halftone(p, 6, "#17070A", 28, .75, "#FFF1CC")) + SV('<path d="M-20 862 L820 772 V1220 H-20Z" fill="#C4161C"/>')
            + T("Flying<br>Racket", "left:10px;right:10px;top:838px;text-align:center;font:160px/.80 Protest;color:#FFF1CC;transform:rotate(-7deg);text-shadow:7px 7px 0 #17070A")
            + T("Nine smashes. No mercy.", "left:44px;top:42px;font:52px Protest;color:#C4161C") + credits(1, "#FFF1CC", 1130))


def spy():
    cols = [("#F2542D", "Hamed Amri", 1.0), ("#0E9594", "Qusai", 1.0), ("#F5DFBB", "Hamed Amri", 1.0), ("#562C2C", "Qusai", 1.0)]
    s = ""
    for i, (bgc, n, k) in enumerate(cols):
        x = i * 215 - 60
        q = art((n, x + 178, 400 + (i % 2) * 90, 380))
        cl = f"polygon({x + 130}px 0,{x + 345}px 0,{x + 215}px 1200px,{x}px 1200px)"
        pal = [["#2A0A0A", "#F5DFBB"], ["#06302F", "#F5DFBB"], ["#2A1414", "#F5DFBB"], ["#1A0808", "#F2542D"]][i]
        s += f'<div class="f" style="clip-path:{cl}"><div class="f" style="background:{bgc}"></div>{img(c.steps(q, [pal[0], pal[0], pal[1]], .8))}</div>'
    return (BG("#12355B") + s + SV('<path d="M-10 850 L810 760 V1210 H-10Z" fill="#0B0B0D"/><circle cx="690" cy="960" r="54" fill="#F5C518"/>')
            + T("The Golden<br>Point Affair", "left:46px;top:884px;font:800 98px/.92 Jost;letter-spacing:-.045em;color:#F5DFBB") + credits(2, "#F2542D", 1112))


def horror():
    p = art(("Saif Bahlani", 560, 520, 330), ("Nawaf Wahaibi", 270, 470, 430))
    mesh = "".join(f'<path d="M{x} 0 V1200" stroke="#000" stroke-width="4"/>' for x in range(-10, 820, 62)) + "".join(f'<path d="M0 {y} H800" stroke="#000" stroke-width="4"/>' for y in range(0, 1210, 62))
    L, al = c.lum(p, g=1.15); yy = np.linspace(.7, 1.9, H)[:, None]
    red = c.out(c.rgb("#120000") * (1 - np.clip(L * yy, 0, 1)[..., None]) + c.rgb("#FF2A12") * np.clip(L * yy, 0, 1)[..., None], al)
    return (BG("radial-gradient(70% 50% at 50% 48%,#5A0500,#0A0000 80%)") + img(red) + SV(mesh) + BG("linear-gradient(transparent 58%,#050000 80%)")
            + T("Don't open<br>the cage", "left:0;right:0;top:822px;text-align:center;font:122px/1.02 Wet;color:#FF2A12") + T("They can hear the ball", "left:0;right:0;top:44px;text-align:center;font:44px Wet;color:#FF2A12") + credits(3, "#A8321F"))


def scifi():
    p = art(("Hamza", 540, 610, 270), ("Aamir Al Saadi", 270, 580, 300))
    r = np.random.default_rng(5); st = "".join(f'<circle cx="{r.uniform(0, 800):.0f}" cy="{r.uniform(0, 800):.0f}" r="{r.uniform(.8, 3):.1f}" fill="#fff" opacity="{r.uniform(.3, 1):.2f}"/>' for _ in range(170))
    planet = ('<defs><radialGradient id="pl" cx=".32" cy=".28" r=".85"><stop offset="0" stop-color="#FFE7B8"/><stop offset=".45" stop-color="#FF7A3D"/><stop offset="1" stop-color="#3A0B4A"/></radialGradient></defs>'
              '<ellipse cx="400" cy="330" rx="470" ry="74" fill="none" stroke="#FFD9A0" stroke-width="16" transform="rotate(-14 400 330)"/><circle cx="400" cy="330" r="240" fill="url(#pl)"/><path d="M-60 440 A470 74 0 0 0 860 220" fill="none" stroke="#FFD9A0" stroke-width="16" transform="translate(0 6)"/>')
    return (BG("linear-gradient(#04121F,#0B3B4F 60%,#0E6E73)") + SV(st + planet) + img(cut(c.duo(p, "#04121F", "#8FF3E8", .85), 960, 180), "filter:drop-shadow(0 0 22px rgba(143,243,232,.55))")
            + T("Zero Gravity<br>Lob", "left:0;right:0;top:876px;text-align:center;font:72px/1.18 Mich;color:#EFFFFC;letter-spacing:.02em") + T("What goes up, stays up", "left:0;right:0;top:52px;text-align:center;font:25px Mich;color:#8FF3E8") + credits(4, "#8FF3E8", 1100))


def noir():
    p = art(("Basil", 590, 500, 260), ("Majdi", 300, 470, 420))
    L, al = c.lum(p, g=1.45); y, x = np.mgrid[0:H, 0:W]; b = ((y + x * .34) % 96) / 96; band = np.clip(np.minimum(b - .10, .62 - b) * 14, 0, 1) * .82 + .18
    im = c.out(np.repeat((L * band * 255)[..., None], 3, 2), al)
    bl = "".join(f'<path d="M-20 {y0} L820 {y0 - 286} V{y0 - 238} L-20 {y0 + 48}Z" fill="#fff" opacity=".13"/>' for y0 in range(60, 1500, 96))
    return (BG("#0C0C0D") + SV(bl) + img(im) + BG("linear-gradient(transparent 60%,#0C0C0D 80%)") + T("The<br>Third Set", "left:44px;top:816px;font:132px/.92 Lime;color:#F3EFE6") + SV('<circle cx="700" cy="902" r="46" fill="#D9211C"/>')
            + T("Everyone at the net was lying.", "left:46px;top:46px;font:33px Lime;color:#F3EFE6") + credits(5, "#B9B5AC", 1112))


def egypt():
    p = art(("amjad", 560, 420, 310), ("Talal Hasni", 250, 400, 330))
    th = "".join(f'<g transform="translate({110 + i * 145} 806)"><circle r="66" fill="{k}"/></g>' for i, k in enumerate(["#1E8C86", "#E23B4E", "#2F4FA3", "#E8891C", "#1E8C86"]))
    small = ""
    for i, n in enumerate(["Hassan Salhi", "Qusai", "Hamza", "Omer Al Rusheidi", "Basil"]):
        q = Image.new("RGBA", (132, 132), (0, 0, 0, 0)); c.place(q, n, 66, 70, 96)
        small += f'<img src="{c.b64(q)}" style="position:absolute;left:{44 + i * 145}px;top:740px;width:132px;height:132px;border-radius:50%">'
    return (BG("linear-gradient(#FFD84A,#FF9E3D 46%,#F0566A 72%)") + SV('<path d="M0 150 Q220 40 420 150 T800 130 V0 H0Z" fill="#E23B4E"/>') + img(cut(p, 790, 120)) + SV('<path d="M0 742 Q400 660 800 742 V1200 H0Z" fill="#FFF3D1" opacity=".96"/>' + th) + small
            + T("ليلة في النادي", "left:0;right:0;top:880px;text-align:center;white-space:nowrap;font:134px/1.2 Lalezar;color:#E23B4E;-webkit-text-stroke:12px #FFD84A;paint-order:stroke fill;filter:drop-shadow(5px 6px 0 #2F1B5A)")
            + T("طلال الحسني · أمجد", "left:0;right:0;top:28px;text-align:center;font:62px/1.1 Lalezar;color:#FFF3D1") + T("ضحك، حب، وكرة ذهبية", "left:0;right:0;top:1086px;text-align:center;font:50px/1.1 Lalezar;color:#2F4FA3"))


def hero():
    p = art(("A10", 570, 520, 300), ("Anas", 270, 440, 330))
    burst = "".join(f"{400 + (520 if i % 2 else 350) * math.cos(math.radians(i * 12)):.0f},{470 + (520 if i % 2 else 350) * math.sin(math.radians(i * 12)):.0f} " for i in range(30))
    dots = '<pattern id="dt" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="8" cy="8" r="4.6" fill="#0A74DA"/></pattern><rect width="800" height="1200" fill="url(#dt)"/>'
    return (BG("#27B7F5") + SV(dots + f'<polygon points="{burst}" fill="#0B0B10" transform="translate(10 12)"/><polygon points="{burst}" fill="#FFE21A" stroke="#0B0B10" stroke-width="9"/>') + img(c.sticker(c.steps(p, ["#0B0B10", "#7A1022", "#F0382B", "#FFC38A", "#FFF3DC"], .8), 7, "#0B0B10"))
            + SV('<path d="M-10 860 L810 800 V1210 H-10Z" fill="#F0382B" stroke="#0B0B10" stroke-width="10"/>') + T("Captain<br>Bandeja", "left:0;right:0;top:812px;text-align:center;font:166px/.84 Bang;color:#FFE21A;-webkit-text-stroke:18px #0B0B10;paint-order:stroke fill;transform:rotate(-4deg)")
            + '<div class="t" style="left:36px;top:36px;background:#fff;border:6px solid #0B0B10;padding:8px 20px;font:42px Bang;color:#0B0B10">With his partner, A10!</div>' + credits(7, "#FFF3DC", 1118))


def monster():
    p = art(("Omer Al Rusheidi", 590, 800, 200), ("Jamal Hasni", 250, 790, 210))
    teeth = "".join(f'<path d="M{212 + i * 42} {392 - 16 * math.sin(i / 9 * math.pi):.0f} l21 58 l21 -58z" fill="#FFF8DC"/>' for i in range(9)) + "".join(f'<path d="M{226 + i * 44} {566 - 0 * i} l20 -52 l20 52z" fill="#FFF8DC"/>' for i in range(8))
    ball = ('<circle cx="400" cy="400" r="330" fill="#15210A"/><circle cx="400" cy="392" r="322" fill="#D8F224"/><path d="M128 210 Q300 330 128 580" fill="none" stroke="#fff" stroke-width="20"/><path d="M672 210 Q500 330 672 580" fill="none" stroke="#fff" stroke-width="20"/>'
            '<ellipse cx="300" cy="262" rx="62" ry="70" fill="#fff"/><ellipse cx="500" cy="262" rx="62" ry="70" fill="#fff"/><circle cx="316" cy="286" r="26" fill="#B3121D"/><circle cx="484" cy="286" r="26" fill="#B3121D"/><path d="M214 176 L372 226 L366 196 L222 142Z M586 176 L428 226 L434 196 L578 142Z" fill="#15210A"/>'
            f'<path d="M196 384 Q400 340 604 384 Q590 590 400 604 Q210 590 196 384Z" fill="#4A0710"/>{teeth}')
    sky = '<path d="M0 800 V700 h50 v-60 h46 v40 h60 v-96 h20 v-24 h16 v24 h20 v96 h70 v-40 h40 v70 h90 v-120 h60 v110 h70 v-66 h50 v40 h40 v-110 h24 v110 h44 v-40 h100 V1200 H0Z" fill="#2B0B3F"/>'
    return (BG("linear-gradient(#FF7A1A,#FF3D57 46%,#7A1C6B 74%)") + SV(ball + sky) + img(c.steps(p, ["#1A0526", "#7A1C6B", "#FF5A3D", "#FFC24A", "#FFF3C4"], .85)) + SV('<path d="M0 940 Q400 900 800 940 V1200 H0Z" fill="#1A0526"/>')
            + T("The ball that<br>ate Muscat", "left:0;right:0;top:930px;text-align:center;font:84px/1.0 Bowl;color:#D8F224;text-shadow:0 6px 0 #B3121D") + credits(8, "#FFC24A", 1112))


def finale():
    p = art(("Said Habsi", 590, 540, 270), ("Sulieman", 285, 510, 320))
    rim = c.duo(p, "#0A0703", "#F2C765", 1.5)
    rays = "".join(f'<path d="M400 480 L{400 + 1300 * math.cos(math.radians(a)):.0f} {480 + 1300 * math.sin(math.radians(a)):.0f} L{400 + 1300 * math.cos(math.radians(a + 3)):.0f} {480 + 1300 * math.sin(math.radians(a + 3)):.0f}Z" fill="#F2C765" opacity=".16"/>' for a in range(0, 360, 9))
    return (BG("radial-gradient(60% 42% at 50% 40%,#FFE9AE,#C98A25 38%,#1A1005 88%)") + SV(rays) + img(cut(rim, 930, 200)) + BG("linear-gradient(transparent 62%,#0A0703 82%)")
            + T("The Last Set", "left:0;right:0;top:890px;text-align:center;font:800 104px/1 Cinz;color:#F7DC93;letter-spacing:-.02em;white-space:nowrap") + T("Every story ends at the net", "left:0;right:0;top:1014px;text-align:center;font:600 34px/1 Cinz;color:#F7DC93") + credits(9, "#C98A25", 1096))


POSTERS = [western, kungfu, spy, horror, scifi, noir, egypt, hero, monster, finale]
CSS = fonts() + """*{margin:0;padding:0;box-sizing:border-box}body{background:#222}.cv{position:relative;width:800px;height:1200px;overflow:hidden}.f{position:absolute;inset:0;width:100%;height:100%}.t{position:absolute}"""
if __name__ == "__main__":
    h = "".join(f'<div class="cv" id="p{i + 1}">{f()}</div>' for i, f in enumerate(POSTERS))
    open(os.path.join(c.SP, "headliners-posters.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{h}")
    print("posters written")
