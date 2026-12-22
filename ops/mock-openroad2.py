# -*- coding: utf-8 -*-
"""OPEN ROAD, rebuilt (owner, 22 Dec 2026: "open road did not look good, will you
be able to enhance" -> "let me see open road too"). The pictures are ray-marched
here (ops/openroad/: a desert road, dunes, boxy 4x4s in any colour), so there is
no stock art and no real car maker. The interface is ROAD SIGNS, the season is
the coast road from Muscat to Salalah, and points move your car up the convoy.

  python3.13 ops/openroad/scenes.py $SP/or2/s.json   then render.mjs each scene to $SP/or2/f/
  python3.13 ops/mock-openroad2.py && node ops/render-headliners.mjs openroad
Names and figures are ILLUSTRATIVE.
"""
import base64
import importlib.util
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "ops", "openroad"))
import scenes as sc  # noqa: E402
_s = importlib.util.spec_from_file_location("cov", os.path.join(HERE, "ops", "mock-headliners-covers.py"))
c = importlib.util.module_from_spec(_s); _s.loader.exec_module(c)
short = c.short
F = os.path.join(c.SP, "or2", "f")
INK = {"red": "#D8321F", "yellow": "#F2B31B", "blue": "#1E8FC4", "white": "#EFE9DA", "green": "#2F8A4E", "orange": "#EE7A1A", "teal": "#19A79A", "pink": "#DB6C86"}
STOPS = [("Muscat", "مسقط"), ("Qurayyat", "قريات"), ("Bimmah", "بمه"), ("Sur", "صور"), ("Ras al Jinz", "رأس الجنز"), ("Wahiba Sands", "رمال وهيبة"), ("Masirah", "مصيرة"), ("Duqm", "الدقم"), ("Mirbat", "مرباط"), ("Salalah", "صلالة")]
BLUE, NIGHT = "#0A4F9E", "#0B1F33"


def fonts():
    o = ""
    for f, n, st, r in (("Ov", "Overpass-latin", "normal", "U+0000-00FF,U+2000-206F"), ("Ov", "Overpass-italic-latin", "italic", "U+0000-00FF,U+2000-206F"), ("Ov", "Cairo-arabic", "normal", "U+0600-06FF")):
        d = base64.b64encode(open(os.path.join(c.V11, "fonts", n + ".woff2"), "rb").read()).decode()
        o += f"@font-face{{font-family:'{f}';font-style:{st};font-weight:400 900;src:url(data:font/woff2;base64,{d}) format('woff2');unicode-range:{r}}}"
    return o


CSS = fonts() + f"""*{{margin:0;padding:0;box-sizing:border-box}}body{{background:#000}}
.board{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'Ov';font-weight:800;color:#fff;background:{NIGHT}}}.a{{position:absolute}}.n{{white-space:nowrap}}.row{{display:flex;align-items:center}}
.bg{{position:absolute;left:0;top:0;width:1080px}}.tag{{position:absolute;right:24px;bottom:12px;font-size:17px;font-weight:600;opacity:.7;z-index:90}}
.sg{{background:{BLUE};border-radius:26px;box-shadow:inset 0 0 0 7px {BLUE},inset 0 0 0 13px #fff,0 10px 26px rgba(20,10,0,.35)}}
.hd{{display:inline-block;border-radius:50%;overflow:hidden;flex:none}}.hd img{{display:block;width:100%}}"""


def scene(n):
    return f'<img class="bg" src="{c.b64(Image.open(os.path.join(F, n + ".png")).convert("RGB"), "JPEG", quality=94)}">'


H = {}


def hd(n, s, col):
    if n not in H:
        q = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); c.place(q, n, 130, 136, 178); H[n] = c.b64(q, "WEBP", quality=90)
    return f'<span class="hd" style="width:{s}px;height:{s}px;background:{INK[col]}"><img src="{H[n]}"></span>'


def poster():
    st = "font:italic 900 292px/.78 Ov;letter-spacing:-.045em"
    return f"""<div class="board" id="or2-poster">{scene("poster")}
  <div class="a n" style="left:48px;top:112px;{st};color:#FFF6E4">Open<br>Road</div>
  <div class="a" style="left:56px;top:604px;font-size:50px;line-height:1.12;color:#FFF6E4">Ten nights. Ten stops.<br>Muscat to Salalah.</div>
  <div class="a sg row" style="left:56px;right:56px;bottom:70px;padding:40px 46px 30px;justify-content:space-between"><div><div style="font-size:66px;line-height:1">Salalah</div><div style="font-size:38px;margin-top:10px;font-weight:700">Starts Monday 4 January</div></div><div style="font-size:76px;line-height:1.1" dir="rtl">صلالة</div></div>
  <div class="tag">Mockup</div></div>"""


def convoy():
    S = sc.S["convoy"]; tags = ""
    for i, (n, p, col) in enumerate(sc.RIVALS):
        rt = i % 2 == 0
        x, y = sc.project(S, 4.2 if rt else -4.2, 0, sc.zc(p))
        dark = col in ("white", "yellow")
        body = f'{hd(n, 92, col)}<div style="padding:8px 16px 0"><div class="n" style="font-size:41px;line-height:1">{short(n)}</div></div><div class="n" style="background:{INK[col]};color:{NIGHT if dark else "#fff"};border-radius:14px;font-size:44px;line-height:1;padding:15px 14px 6px;margin:0 12px">{p}</div>'
        tags += f'<div class="a row" style="{"left:" + str(round(x + 12)) + "px" if rt else "right:" + str(round(1080 - x + 12)) + "px"};top:{y - 46:.0f}px;background:{NIGHT};border-radius:50px 24px 24px 50px;box-shadow:0 8px 18px rgba(40,15,0,.4)">{body}</div>'
    return f"""<div class="board" id="or2-convoy">{scene("convoy")}{tags}
  <div class="a sg" style="left:36px;top:36px;width:480px;padding:38px 42px 26px"><div style="font-size:74px;line-height:.95;letter-spacing:-.02em">The convoy</div><div style="font-size:33px;font-weight:700;margin-top:12px;line-height:1.15">After stop 6 of 10. Every point moves you forward.</div></div>
  <div class="tag">Mockup, figures invented</div></div>"""


def live():
    out = ""
    for i, (l, r, x, y, a, b) in enumerate(sc.LIVE):
        t = 300 + i * 402
        def bar(p, g, col, top, lab=""):
            dk = col in ("white", "yellow")
            return (f'<div class="a row" style="left:28px;right:28px;top:{top}px;height:70px"><div class="row" style="width:128px">{hd(p[0], 70, col)}<span style="margin-left:-14px">{hd(p[1], 70, col)}</span></div>'
                    f'<div class="n" style="flex:1;font-size:42px;padding:8px 0 0 22px">{short(p[0])} &amp; {short(p[1])}</div>{lab}<div style="width:86px;height:70px;border-radius:14px;text-align:center;background:{INK[col]};color:{NIGHT if dk else "#fff"};font-size:60px;line-height:1;padding-top:12px">{g}</div></div>')
        sign = f'<div class="sg n" style="font-size:29px;border-radius:14px;padding:17px 22px 9px;margin-right:22px;box-shadow:inset 0 0 0 4px {BLUE},inset 0 0 0 7px #fff">Court {i + 1}</div>'
        im = c.b64(Image.open(os.path.join(F, f"court{i + 1}.png")).convert("RGB"), "JPEG", quality=94)
        out += f'<div class="a" style="left:0;right:0;top:{t}px;height:396px">{bar(l, x, a, 0, sign)}<img class="a" src="{im}" style="left:0;top:76px;width:1080px;height:212px;object-fit:cover">{bar(r, y, b, 294)}'
    return f"""<div class="board" id="or2-live"><div class="a sg row" style="left:28px;right:28px;top:28px;padding:42px 46px 30px;justify-content:space-between"><div><div style="font-size:40px;font-weight:700;line-height:1">Stop 8</div><div style="font-size:112px;line-height:.95;letter-spacing:-.02em;margin-top:6px">Duqm</div></div><div style="font-size:100px;line-height:1.1" dir="rtl">الدقم</div></div>{out}
  <div class="tag" style="bottom:4px">Mockup, scores invented</div></div>"""


def arrive():
    im = Image.new("RGBA", (1080, 1100), (0, 0, 0, 0))
    c.place(im, "Nawaf Wahaibi", 790, 420, 330); c.place(im, "Aamir Al Saadi", 330, 400, 350)
    return f"""<div class="board" id="or2-arrive">{scene("arrive")}
  <div class="a" style="left:150px;top:0;width:16px;height:120px;background:#C9CDD0"></div><div class="a" style="right:150px;top:0;width:16px;height:120px;background:#C9CDD0"></div>
  <div class="a sg row" style="left:56px;right:56px;top:84px;padding:52px 54px 36px;justify-content:space-between"><div style="font-size:150px;line-height:.95;letter-spacing:-.03em">Duqm</div><div style="font-size:128px;line-height:1.1" dir="rtl">الدقم</div></div>
  <div class="a n" style="left:0;right:0;top:392px;text-align:center;font:italic 900 128px/1 Ov;letter-spacing:-.04em;color:#FFF6E4">First to arrive</div>
  <img class="a" src="{c.b64(im, "WEBP", quality=93)}" style="left:0;top:660px;width:1080px;filter:drop-shadow(0 0 26px rgba(60,20,0,.45)) saturate(.95)">
  <div class="a" style="left:0;right:0;bottom:0;height:470px;background:{NIGHT}"></div>
  <div class="a n" style="left:56px;top:1490px;font:italic 900 124px/1 Ov;letter-spacing:-.04em">Aamir &amp; Nawaf</div>
  <div class="a" style="left:56px;right:56px;top:1636px;font-size:46px;line-height:1.18;font-weight:700">Beat Qusai &amp; Anas 9-5 in the final<br><span style="color:#F2B31B">14 OMR voucher each</span></div>
  <div class="a row" style="left:56px;right:56px;bottom:56px;justify-content:space-between;font-size:36px"><span>Stop 8 of 10</span><span>Next: Mirbat, 2X</span></div>
  <div class="tag">Mockup, result invented</div></div>"""


def phone():
    now = 6
    li = ""
    for i, (e, a) in enumerate(STOPS[4:10], 4):
        done, nx = i < now, i == now
        li += (f'<div class="a" style="left:56px;top:{1194 + (i - 4) * 106}px;width:44px;height:44px;border-radius:50%;background:{"#19A79A" if done else ("#F2B31B" if nx else NIGHT)};border:6px solid {"#19A79A" if done else ("#F2B31B" if nx else "#5C7288")};z-index:3"></div>'
               f'<div class="a row" style="left:134px;right:56px;top:{1190 + (i - 4) * 106}px;justify-content:space-between;color:{"#8FA3B5" if done else "#fff"}"><span class="n" style="font-size:47px;padding-top:8px;line-height:1">{e}{" <span style=color:#F2B31B>2X</span>" if i > 7 else ""}</span><span dir="rtl" style="font-size:40px;line-height:1.2">{a}</span></div>')
    return f"""<div class="board" id="or2-phone">{scene("garage")}
  <div class="a n" style="left:48px;top:52px;font:italic 900 64px/1 Ov;letter-spacing:-.04em;color:#FFF6E4">Open Road</div>
  <div class="a" style="left:0;right:0;top:770px;bottom:0;background:{NIGHT};border-radius:44px 44px 0 0"></div>
  <div class="a row" style="left:48px;right:48px;top:806px;justify-content:space-between"><div class="row">{hd("Majdi", 124, "teal")}<div style="padding:12px 0 0 26px"><div style="font:italic 900 86px/.9 Ov;letter-spacing:-.04em">Majdi</div><div style="font-size:33px;font-weight:700;color:#A9BACA;margin-top:4px">5th in the convoy</div></div></div><div style="text-align:right;padding-top:12px"><div style="font-size:92px;line-height:.9">41</div><div style="font-size:31px;font-weight:700;color:#A9BACA;margin-top:4px">3 behind Hamed</div></div></div>
  <div class="a sg row" style="left:40px;right:40px;top:964px;padding:34px 38px 24px;justify-content:space-between"><div><div style="font-size:33px;font-weight:700;line-height:1">Next stop, Monday 25 January</div><div style="font-size:72px;line-height:1;margin-top:12px">Masirah</div></div><div style="background:#F2B31B;color:{NIGHT};font-size:40px;line-height:1;border-radius:16px;padding:30px 28px 22px">I'm in</div></div>
  <div class="a" style="left:75px;top:1200px;width:6px;height:530px;background:linear-gradient(#19A79A 0 40%,#5C7288 40%);z-index:2"></div>{li}
  <div class="a n" style="left:48px;bottom:46px;font-size:33px;font-weight:700;color:#A9BACA">Pit stop: check in by 6 PM for +2</div>
  <div class="tag">Mockup, figures invented</div></div>"""


if __name__ == "__main__":
    h = "".join(f() for f in (poster, convoy, live, arrive, phone))
    open(os.path.join(c.SP, "headliners-openroad.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{h}")
    print("openroad page written")
