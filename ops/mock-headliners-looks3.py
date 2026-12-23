# -*- coding: utf-8 -*-
"""HEADLINERS night looks, third pass (owner, 23 Dec: "i liked the retro 80s look for disco, but change the name", "khaleeji cassettes were
nice", "hiphop still no good"). Retro = the first screen with a new title; Khaliji = its cassettes as real objects on a woven rug;
Hip-hop = two new directions: a drum machine whose pads ARE the buttons, and a painted brick wall. Buttons keep their coordinates.
  $S/bv/bin/python ops/headliners-sets3d.py cassettes|machine|brick $S/wall/<name>.png 12     (25 s each)
  python3.13 ops/mock-headliners-looks3.py && node ops/render-headliners.mjs looks3      TITLE=Groove. ILLUSTRATIVE figures."""
import importlib.util, os
import cv2, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("lk", os.path.join(HERE, "ops", "mock-headliners-looks.py")); L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
c, short, C4, k = L.c, L.short, L.C4, L.k
wall = lambda n: c.b64(Image.open(os.path.join(c.SP, "wall", n + ".png")).convert("RGB"), "JPEG", quality=93)
board = lambda i, bg, ink, inner: f'<div class="board" id="hl3-{i}" style="background:{bg};color:{ink}">{inner}<div class="tag" style="bottom:2px">Mockup</div></div>'


def head(n, treat, s=300, hh=210, sy=.5):
    """one head, its shoulders fading out so no crop edge shows"""
    q = Image.new("RGBA", (s, s), (0, 0, 0, 0)); c.place(q, n, s / 2, s * sy, hh); a = np.asarray(q).astype(np.float32)
    y, x = np.mgrid[:s, :s] / (s - 1); a[..., 3] *= np.clip((1 - y) / .14, 0, 1) * np.clip(x / .1, 0, 1) * np.clip((1 - x) / .1, 0, 1)
    return c.b64(treat(Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")), "WEBP", quality=92)


def tone(im, g=1.):
    a = np.asarray(im).astype(np.float32); G = a[..., 0] * .22 + a[..., 1] * .62 + a[..., 2] * .16; G = cv2.createCLAHE(1.8, (4, 4)).apply(G.clip(0, 255).astype("uint8")).astype(np.float32)
    p, z = np.percentile(G[a[..., 3] > 128], (3, 97)); return np.clip((G - p) / (z - p), 0, 1) ** g, a[..., 3] / 255


def lcd(im, px=3):
    """a dot-matrix screen: dark dots, ordered dither"""
    G, al = tone(im, .72); G = G * G * (3 - 2 * G); h, w = G.shape; G, al = (cv2.resize(v, (w // px, h // px), interpolation=cv2.INTER_AREA) for v in (G, al)); B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + .03
    m = (G < np.tile(B, (h // px // 4 + 1, w // px // 4 + 1))[:G.shape[0], :G.shape[1]]) & (al > .45); m = np.repeat(np.repeat(m, px, 0), px, 1).astype(np.float32); y, x = np.mgrid[:m.shape[0], :m.shape[1]]; m *= .72 + .28 * ((x % px > 0) & (y % px > 0)); return c.out(np.full((*m.shape, 3), c.rgb("#2A1002")), m)


def stencil(col, dark):
    def f(im):
        G, al = tone(im, .95); G = cv2.GaussianBlur(G, (0, 0), 1.1); m = np.clip((G - .47) / .05, 0, 1); return c.out(c.rgb(dark) * (1 - m[..., None]) + c.rgb(col) * m[..., None], al * (.93))
    return f


def retro():
    t = os.environ.get("TITLE", "Groove"); s = k.live().replace("hl-kiosk-live", "hl3-retro"); a = ">Disco</div>"; assert a in s; return s.replace(a, f">{t}</div>")


def khaliji():
    AR = "٠١٢٣٤٥٦٧٨٩"; rot = (1.3, -1.1, -1.2, 1.0); o = ""
    old = lambda im: im
    for i, (l, r, x, y) in enumerate(C4):
        px, py = 36 + (i % 2) * 514, 318 + (i // 2) * 494
        hs = "".join(f'<img src="{head(n, old, 300, 214, .47)}" class="a" style="left:{q}px;top:0;width:162px;height:162px">' for n, q in zip((*l, *r), (6, 104, 232, 330)))
        nm = lambda q, s: f'<div class="a n" style="{s}:32px;top:192px;font:700 27px/1 Fam;color:#1A1210">{short(q[0])} &amp; {short(q[1])}</div>'
        o += (f'<div class="a" style="left:{px}px;top:{py}px;width:494px;height:480px;transform:rotate({rot[i]}deg)"><div class="a" style="left:9px;top:0;width:476px;height:153px;overflow:hidden">{hs}</div>{nm(l, "left")}{nm(r, "right")}'
              f'<div class="a n" style="left:150px;right:150px;top:288px;text-align:center;font:100px/1 Lalezar;color:#FFE7A8">{x}:{y}</div><div class="a n" style="left:0;right:0;top:426px;text-align:center;font:38px/1 Lalezar;color:#F1E4C4">ملعب {AR[i + 1]}</div></div>')
    return board("khaliji", f"#7a1414 url({wall('cassettes')})", "#FFF1CF", f'<div class="a n" dir="rtl" style="right:40px;top:96px;font:158px/1.2 Lalezar;color:#FFDF8A;text-shadow:0 5px 0 #4d0b0c,0 10px 18px rgba(0,0,0,.4)">ليلة خليجية</div><div class="a n" style="left:42px;top:122px;font:84px/1 Lalezar;text-shadow:0 4px 0 #4d0b0c">18:42</div><div class="a n" style="left:42px;top:226px;font:700 34px/1 Fam;text-shadow:0 2px 6px #4d0b0c">Tap your cassette</div>{o}'
        + L.nxt("#F1E4C4", "#3A0D0C", "Lalezar", 'Next on stage <span style="float:right" dir="rtl">الأغنية القادمة</span>', 6, "#A3161A", 50) + L.dock("#17120F", "#E08A1E", "#17120F", "#F1E4C4", "#17120F", "#F1E4C4", "#0D0A09", "#F1E4C4", "Lalezar", 10, 62))


def machine():
    I = "#2A1002"; o = ""
    for i, (l, r, x, y) in enumerate(C4):
        t = 312 + i * 250; f = lambda q: "".join(f'<img src="{head(n, lcd, 186, 152, .5)}" style="width:186px;height:186px;margin-left:{-34 if j else 0}px;image-rendering:pixelated">' for j, n in enumerate(q)); eq = "".join(f'<i style="width:9px;height:{h * 7}px;background:repeating-linear-gradient(0deg,{I} 0 5px,transparent 5px 7px)"></i>' for h in (3, 6, 4, 8, 5, 7, 2, 5, 8, 4, 6, 3))
        nm = lambda q, s: f'<div class="a n" style="{s}:56px;width:350px;top:{t + 176}px;text-align:center;font:700 32px/1 Fam">{short(q[0])} &amp; {short(q[1])}</div>'
        o += (f'<div class="a row" style="left:56px;top:{t + 14}px;height:160px;overflow:hidden;align-items:flex-start">{f(l)}</div><div class="a row" style="right:56px;top:{t + 14}px;height:160px;overflow:hidden;align-items:flex-start">{f(r)}</div>{nm(l, "left")}{nm(r, "right")}'
              f'<div class="a n" style="left:380px;right:380px;top:{t + 26}px;text-align:center;font:26px/1 Press">Court {i + 1}</div><div class="a n" style="left:370px;right:370px;top:{t + 70}px;text-align:center;font:100px/1 Press;letter-spacing:-.1em">{x}<span style="font-size:52px;vertical-align:22px;margin:0 6px 0 14px">-</span>{y}</div><div class="a row" style="left:410px;right:410px;top:{t + 176}px;height:34px;justify-content:center;gap:6px;align-items:flex-end;transform:scaleY(.55);transform-origin:50% 100%">{eq}</div>')
    n = "".join(f'<div class="row" style="justify-content:space-between;font-weight:700;font-size:37px;line-height:1;padding:18px 0;border-top:5px dotted {I}"><span>{a}</span><span>{b_}</span></div>' for a, b_ in L.NEXT)
    P = lambda x, y, w, h, t, col, st: f'<div class="a bt n" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;color:{col};{st}">{t}</div>'
    d = P(32, 1654, 480, 136, "Enter a score", "#fff", "font:900 47px/1 ArchX;letter-spacing:-.05em") + P(530, 1654, 276, 136, "Soundcheck", "#1C1C1E", "font:700 40px/1 Fam") + P(824, 1654, 224, 136, "Fix a<br>score", "#fff", "font:700 36px/1.05 Fam") + "".join(P(14 + i * 212, 1822, 200, 84, t, "#fff", "font:700 34px/1 Fam") for i, t in enumerate(("Tables", "Bracket", "Tonight", "Charts", "Crew")))
    return board("hiphop-a", f"#333 url({wall('machine')})", I, f'<div class="a n" style="left:30px;top:26px;font:900 168px/1 ArchX;letter-spacing:-.09em;color:#1C1C1E">Hip-hop</div><div class="a n" style="left:38px;top:238px;font:700 35px/1 Fam;color:#1C1C1E">Night 3. Tap your court to add a score.</div><div class="a n" style="left:796px;width:252px;top:70px;text-align:center;font:42px/1 Press;letter-spacing:-.06em">18:42</div>{o}<div class="a" style="left:32px;right:32px;top:1318px;height:284px;padding:34px 38px"><div class="n" style="font:38px/1 Press;letter-spacing:-.04em;margin-bottom:24px">Next up</div>{n}</div>{d}')


def brick():
    cols = [("#FF4FA3", "#2B0B3F"), ("#19D3C5", "#0C2B4A"), ("#FFC21A", "#3F1236"), ("#8E6BFF", "#170F45")]; o = ""
    for i, (l, r, x, y) in enumerate(C4):
        t = 312 + i * 250; a, d = cols[i]; f = lambda q: "".join(f'<img src="{head(n, stencil("#FFF4E4", d), 300, 226, .49)}" style="width:196px;height:196px;margin-left:{-34 if j else 0}px">' for j, n in enumerate(q))
        nm = lambda q, s, g: f'<div class="a n" style="{s}:44px;width:370px;top:{t + 168}px;text-align:center;font:50px/60px Sedg;color:#fff;background:{d};height:62px;transform:rotate({g}deg)">{short(q[0])} &amp; {short(q[1])}</div>'
        o += (f'<div class="a" style="left:32px;right:32px;top:{t}px;height:232px;background:{a};filter:url(#rough);opacity:.97"></div><div class="a row" style="left:42px;top:{t + 0}px">{f(l)}</div><div class="a row" style="right:42px;top:{t + 0}px">{f(r)}</div>{nm(l, "left", -1)}{nm(r, "right", 1)}'
              f'<div class="a n" style="left:380px;right:380px;top:{t + 24}px;text-align:center;font:42px/1.1 Sedg;color:{d}">Court {i + 1}</div><div class="a n" style="left:360px;right:360px;top:{t + 58}px;text-align:center;font:146px/1.1 Sedg;color:#fff;text-shadow:6px 6px 0 {d}">{x}-{y}</div>')
    paint = (f'<svg class="f" viewBox="0 0 1080 1920"><defs><filter id="rough" x="-2%" y="-4%" width="104%" height="108%"><feTurbulence baseFrequency=".02 .06" numOctaves="4" seed="5"/><feDisplacementMap in="SourceGraphic" scale="20" yChannelSelector="G"/></filter><filter id="mist"><feGaussianBlur stdDeviation="55"/></filter></defs><rect width="1080" height="1920" fill="#20123F"/><g filter="url(#mist)" opacity=".85"><ellipse cx="230" cy="90" rx="330" ry="120" fill="#FF2E88"/><ellipse cx="800" cy="170" rx="330" ry="110" fill="#13A8C9"/><ellipse cx="60" cy="1100" rx="150" ry="420" fill="#1590B8"/><ellipse cx="1050" cy="1450" rx="160" ry="400" fill="#E0267C"/></g></svg>'
             f'<div class="a n" style="left:44px;top:4px;font:236px/1.1 Sedg;color:#fff;letter-spacing:-.02em;transform:rotate(-3deg);text-shadow:9px 9px 0 #20123F,0 0 26px rgba(255,255,255,.35)">Hip-hop</div><div class="a n" style="right:40px;top:44px;font:84px/1 Sedg;color:#FFC21A">18:42</div><div class="a n" style="right:42px;top:238px;font:44px/1.1 Sedg;color:#fff">Tap your court</div>{o}')
    return board("hiphop-b", "#20123F", "#fff", f'{paint}<div class="f" style="background:url({wall("brick")});mix-blend-mode:multiply;filter:contrast(.9) brightness(1.3)"></div>' + L.nxt("#0E0820", "#fff", "Sedg", "Next up", 0, "#FF4FA3", 68) + L.dock("#0E0820", "#FFC21A", "#20123F", "#fff", "#20123F", "#fff", "#070312", "#fff", "Sedg", 0, 76))


if __name__ == "__main__":
    open(os.path.join(c.SP, "headliners-looks3.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{k.CSS}</style>" + retro() + khaliji() + machine() + brick()); print("looks3 written")
