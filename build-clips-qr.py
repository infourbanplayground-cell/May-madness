# -*- coding: utf-8 -*-
"""THE COURT QR SIGNS — Urban Playground's own, not a volume's.

Two signs on one template, so they read as a pair on the wall and are told
apart at a glance (owner, 1 Dec 2026: "keep it urban design so we can use it
after Heist ... one for highlights and one for recording a game"):

  record      RECORD YOUR GAME  -> SaveMyPlay session start (scan, pick the
              court, tap REC). URL decoded from SaveMyPlay's own poster,
              brand/clips-qr/source/savemyplay-record-poster.png.
  highlights  REPLAY THE POINT  -> the club's SaveMyPlay highlights page
              (highlightsUrl in national-season.json).

House look: the club mark (single-ink cream), the floodlit court, Archivo
condensed + JetBrains Mono, on TERRACOTTA (owner, 1 Dec: "I want a terracotta
feel") — clay ground, cream type, deep brown second line. The palette is the
:root tokens in page() and nowhere else. No volume art,
so they outlive every season.

  python3.13 build-clips-qr.py && node ops/render-clips-qr.mjs && python3.13 ops/check-clips-qr.py
"""
import base64, json, os, sys

import segno

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

OUT = os.path.join(HERE, "brand", "clips-qr")
NA = json.load(open(os.path.join(HERE, "national-season.json")))

SIGNS = {
    "record": dict(
        url="https://savemyplay.com/session-start/400475?code=2253",
        pill='<span class="dot"></span>REC',
        kick="Record the whole game",
        h1=("Record", "your game"),
        lede="Scan, pick your court and tap REC. Your game goes straight to your phone.",
        cta="Scan to record", badge='<i class="bdot"></i>',
        steps=[("Scan", "Point your phone camera at the code"),
               ("Pick your court", "Then tap REC to start recording"),
               ("Play", "Watch and share your game after")]),
    "highlights": dict(
        url=NA["highlightsUrl"],
        pill='<span class="tri"></span>REPLAY',
        kick="Instant replay",
        h1=("Replay", "the point"),
        lede="Hit the button on your court after a big point. The clip is waiting for you here.",
        cta="Scan to watch", badge='<i class="btri"></i>',
        steps=[("Press", "The button on your court after a big point"),
               ("Scan", "Point your phone camera at the code"),
               ("Watch", "See it again and send it to the group")]),
}
for s in SIGNS.values():
    assert s["url"].startswith("https://savemyplay.com/"), s["url"]

SIZES = {"poster": (1080, 1527), "story": (1080, 1920)}   # poster = A4 at 2.3x


def data_url(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def qr_svg(url):
    q = segno.make(url, error="h", boost_error=False)   # H: room for the centre badge
    m = q.matrix
    n = len(m)
    rects = "".join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>'
                    for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return n, f'<svg class="qr" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><g fill="#2B1208">{rects}</g></svg>'


FONTS = None


def page(name, kind):
    global FONTS
    FONTS = FONTS or bundle()
    S = SIGNS[name]
    W, H = SIZES[kind]
    story = kind == "story"
    n, svg = qr_svg(S["url"])
    court = data_url(os.path.join(HERE, "brand/landing/hero-court.jpg"), "image/jpeg")
    mark = data_url(os.path.join(HERE, "brand/clips-qr/source/up-mark-cream.png"), "image/png")
    top, bot = (220, 210) if story else (96, 80)     # Instagram chrome / reply bar
    qrw = 470 if story else 500
    steps = "".join(f'<div class="st"><b>{i}</b><div><h3>{t}</h3><p>{d}</p></div></div>'
                    for i, (t, d) in enumerate(S["steps"], 1))
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{name} {kind}</title><style>
{FONTS}
* {{ box-sizing:border-box; margin:0; padding:0 }}
/* TERRACOTTA (owner, 1 Dec 2026: "I want a terracotta feel"). The palette
   lives here and nowhere else in the page. */
:root {{ --clay:#A9492B; --clay-hi:#C65F38; --clay-lo:#7E3219; --cream:#F6E7D3; --cream-2:#F3D9C3;
         --ink:#2B1208; --mute:#F0C9AE; --rec:#E8262C; }}
html,body {{ width:{W}px; height:{H}px; background:var(--clay-lo); overflow:hidden }}
.c {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; color:var(--cream); font-family:'Archivo',sans-serif;
      background:radial-gradient(ellipse 120% 70% at 50% 0%, var(--clay-hi) 0%, var(--clay) 45%, var(--clay-lo) 100%) }}
.bg {{ position:absolute; left:0; right:0; top:0; height:{int(H*.62)}px; background:url({court}) center 40%/cover; opacity:.55; mix-blend-mode:soft-light; filter:grayscale(1) contrast(1.3);
      -webkit-mask-image:linear-gradient(180deg,#000 55%,transparent 100%); mask-image:linear-gradient(180deg,#000 55%,transparent 100%) }}
.wash {{ position:absolute; inset:0; background:
   radial-gradient(ellipse 70% 35% at 75% 4%, rgba(255,214,170,.18), transparent 60%),
   linear-gradient(180deg, transparent 40%, rgba(126,50,25,.55) 100%); }}
.grid {{ position:absolute; inset:0; opacity:.5; background:
   linear-gradient(rgba(246,231,211,.06) 1px, transparent 1px) 0 0/54px 54px,
   linear-gradient(90deg, rgba(246,231,211,.06) 1px, transparent 1px) 0 0/54px 54px; }}
/* the viewfinder: four orange corners, the camera this sign is about */
.vf {{ position:absolute; inset:{top - 50 if story else 38}px 38px {bot - 50 if story else 38}px; pointer-events:none }}
.vf i {{ position:absolute; width:96px; height:96px; border:0 solid var(--cream) }}
.vf i:nth-child(1) {{ left:0; top:0; border-width:6px 0 0 6px }}
.vf i:nth-child(2) {{ right:0; top:0; border-width:6px 6px 0 0 }}
.vf i:nth-child(3) {{ left:0; bottom:0; border-width:0 0 6px 6px }}
.vf i:nth-child(4) {{ right:0; bottom:0; border-width:0 6px 6px 0 }}
.pad {{ position:absolute; inset:{top}px 88px {bot}px; display:flex; flex-direction:column }}
.row {{ display:flex; align-items:center; justify-content:space-between }}
.mark {{ height:{140 if story else 128}px; width:auto; display:block }}
.pill {{ display:inline-flex; align-items:center; gap:14px; padding:14px 26px 14px 22px; border-radius:999px;
         background:var(--cream); color:var(--ink); font:700 30px/1 'JetBrains Mono'; letter-spacing:.14em }}
.dot {{ width:22px; height:22px; border-radius:50%; background:var(--rec); box-shadow:0 0 0 5px rgba(232,38,44,.22) }}
.tri {{ width:0; height:0; border-left:20px solid var(--clay); border-top:12px solid transparent; border-bottom:12px solid transparent }}
.kick {{ margin-top:{36 if story else 34}px; font:700 24px/1 'JetBrains Mono'; letter-spacing:.24em; color:var(--ink); text-transform:uppercase }}
h1 {{ margin-top:16px; font-weight:900; font-stretch:72%; font-size:{150 if story else 150}px; line-height:.92; text-transform:uppercase }}
h1 span {{ display:block; white-space:nowrap }}
h1 span + span {{ color:var(--ink) }}
.lede {{ margin-top:22px; max-width:820px; font:500 30px/1.32 'Archivo'; font-stretch:100%; color:var(--cream-2) }}
.main {{ margin-top:{40 if story else 44}px; display:flex; {"flex-direction:column; align-items:center; gap:36px" if story else "gap:44px; align-items:center"} }}
.card {{ flex:none; background:var(--cream); border-radius:30px; padding:26px 26px 18px; display:flex; flex-direction:column; align-items:center;
         box-shadow:0 0 0 6px var(--ink), 0 30px 60px rgba(60,20,8,.45) }}
.qrbox {{ position:relative; width:{qrw}px; height:{qrw}px }}
.qr {{ width:100%; height:100%; display:block }}
.badge {{ position:absolute; left:50%; top:50%; width:{int(qrw*.19)}px; height:{int(qrw*.19)}px; transform:translate(-50%,-50%);
          border-radius:50%; background:var(--ink); box-shadow:0 0 0 {int(qrw*.022)}px var(--cream); display:flex; align-items:center; justify-content:center }}
.badge .bdot {{ width:44%; height:44%; border-radius:50%; background:var(--rec) }}
.badge .btri {{ width:0; height:0; margin-left:9%; border-left:{int(qrw*.06)}px solid var(--clay-hi); border-top:{int(qrw*.036)}px solid transparent; border-bottom:{int(qrw*.036)}px solid transparent }}
.cta {{ margin-top:14px; font:900 36px/1 'Archivo'; font-stretch:72%; letter-spacing:.06em; text-transform:uppercase; color:var(--ink) }}
.steps {{ display:flex; flex-direction:column; gap:{30 if story else 34}px; {"width:100%; flex-direction:row; justify-content:space-between" if story else ""} }}
.st {{ display:flex; gap:18px; align-items:flex-start; {"flex:1; flex-direction:column; align-items:center; text-align:center" if story else ""} }}
.st b {{ flex:none; display:inline-flex; width:58px; height:58px; border-radius:50%; align-items:center; justify-content:center;
         background:var(--cream); color:var(--clay-lo); font:700 30px/1 'JetBrains Mono' }}
.st h3 {{ font-weight:900; font-stretch:72%; font-size:{40 if story else 44}px; line-height:1; text-transform:uppercase }}
.st p {{ margin-top:6px; font:500 23px/1.25 'Archivo'; color:var(--cream-2); max-width:{300 if story else 330}px }}
.foot {{ margin-top:auto; padding-bottom:6px; display:flex; justify-content:space-between; align-items:flex-end;
         font:500 20px/1.3 'JetBrains Mono'; letter-spacing:.14em; text-transform:uppercase; color:var(--mute) }}
.foot em {{ font-style:normal; color:var(--cream) }}
</style></head><body><div class="c" data-qr-modules="{n}">
<div class="bg"></div><div class="wash"></div><div class="grid"></div>
<div class="vf"><i></i><i></i><i></i><i></i></div>
<div class="pad">
  <div class="row"><img class="mark" src="{mark}" alt="Urban Playground"><span class="pill">{S['pill']}</span></div>
  <div class="kick">Urban Playground · Muscat</div>
  <h1><span>{S['h1'][0]}</span><span>{S['h1'][1]}</span></h1>
  <p class="lede">{S['lede']}</p>
  <div class="main">
    <div class="card"><div class="qrbox">{svg}<div class="badge">{S["badge"]}</div></div>
      <div class="cta">{S['cta']}</div></div>
    <div class="steps">{steps}</div>
  </div>
  <div class="foot"><span>No app needed</span><span>Powered by <em>SaveMyPlay</em></span></div>
</div></div></body></html>"""


def both_page():
    """ONE A4 poster carrying BOTH codes (owner, 1 Dec: "one poster with both",
    "people need to know just seeing the poster").

    The glance test decides the layout: from across the court the only
    question is WHICH code, and the answer is WHEN — before you play, or after
    a big point. So that is the first thing each half says, then one verb in
    huge type with its icon, then the code. The halves are opposite inks
    (dark / cream) so they can never be read as one panel or mixed up.
    """
    global FONTS
    FONTS = FONTS or bundle()
    W, H = 1080, 1527
    court = data_url(os.path.join(HERE, "brand/landing/hero-court.jpg"), "image/jpeg")
    mark = data_url(os.path.join(HERE, "brand/clips-qr/source/up-mark-cream.png"), "image/png")
    # SaveMyPlay's own logo, cut from their poster (owner, 1 Dec: "so they know
    # what the button is for" — the court button carries this mark)
    smp = data_url(os.path.join(HERE, "brand/clips-qr/source/savemyplay-logo.png"), "image/png")
    qrw = 362
    halves = [
        dict(cls="dark", url=SIGNS["record"]["url"], when="Before you play",
             icon='<i class="ico dot"></i>', verb="Record", what="the whole match",
             badge='<i class="bdot"></i>', steps=["Scan", "Pick your court", "Tap REC"], cta="Scan to record"),
        dict(cls="light", url=SIGNS["highlights"]["url"], when="After a big point",
             icon='<i class="ico tri"></i>', verb="Replay", what="the last point",
             badge='<i class="btri"></i>', steps=[f'Press <span class="smp"><img src="{smp}" alt="SaveMyPlay"></span><small>the button on your court</small>', "Scan", "Watch &amp; share"], cta="Scan to watch"),
    ]
    panels = ""
    for h in halves:
        n, svg = qr_svg(h["url"])
        steps = "".join(f"<li><b>{i}</b><span>{t}</span></li>" for i, t in enumerate(h["steps"], 1))
        panels += f"""<section class="half {h['cls']}" data-url="{h['url']}">
  <div class="when">{h['when']}</div>
  <div class="verb">{h['icon']}<span>{h['verb']}</span></div>
  <div class="what">{h['what']}</div>
  <div class="card"><div class="qrbox">{svg}<div class="badge">{h['badge']}</div></div><div class="cta">{h['cta']}</div></div>
  <ol>{steps}</ol>
</section>"""
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Record &amp; replay</title><style>
{FONTS}
* {{ box-sizing:border-box; margin:0; padding:0 }}
:root {{ --clay:#A9492B; --clay-hi:#C65F38; --clay-lo:#7E3219; --cream:#F6E7D3; --cream-2:#F3D9C3;
         --ink:#2B1208; --ink-2:#4A2414; --mute:#F0C9AE; --rec:#E8262C; }}
html,body {{ width:{W}px; height:{H}px; background:var(--clay-lo); overflow:hidden }}
.c {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; color:var(--cream); font-family:'Archivo',sans-serif;
      background:radial-gradient(ellipse 120% 70% at 50% 0%, var(--clay-hi) 0%, var(--clay) 45%, var(--clay-lo) 100%) }}
.bg {{ position:absolute; left:0; right:0; top:0; height:560px; background:url({court}) center 40%/cover; opacity:.5; mix-blend-mode:soft-light;
       filter:grayscale(1) contrast(1.3); -webkit-mask-image:linear-gradient(180deg,#000 50%,transparent 100%); mask-image:linear-gradient(180deg,#000 50%,transparent 100%) }}
.pad {{ position:absolute; inset:64px 64px 52px; display:flex; flex-direction:column }}
header {{ display:flex; align-items:center; gap:34px; padding-top:6px }}
.mark {{ height:150px; width:auto; display:block; flex:none }}
.kick {{ font:700 22px/1 'JetBrains Mono'; letter-spacing:.24em; color:var(--ink); text-transform:uppercase }}
h1 {{ margin-top:12px; font-weight:900; font-stretch:72%; font-size:112px; line-height:.9; text-transform:uppercase }}
h1 span {{ display:block; white-space:nowrap }} h1 span + span {{ color:var(--ink) }}
.sub {{ margin-top:30px; font:600 32px/1.2 'Archivo'; color:var(--cream-2) }}
.sub b {{ color:var(--cream); font-weight:800 }}
.duo {{ margin-top:30px; flex:1; display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:24px }}
.half {{ border-radius:34px; padding:30px 26px 28px; display:flex; flex-direction:column; align-items:center; text-align:center }}
.half.dark {{ background:var(--ink); color:var(--cream); box-shadow:0 24px 50px rgba(60,20,8,.45) }}
.half.light {{ background:var(--cream); color:var(--ink); box-shadow:0 24px 50px rgba(60,20,8,.35) }}
.when {{ display:inline-block; padding:12px 20px; border-radius:999px; font:700 21px/1 'JetBrains Mono'; letter-spacing:.14em; text-transform:uppercase }}
.dark .when {{ background:var(--clay); color:var(--cream) }}
.light .when {{ background:var(--ink); color:var(--cream) }}
.verb {{ margin-top:22px; display:flex; align-items:center; gap:18px; font-weight:900; font-stretch:72%; font-size:100px; line-height:.86; text-transform:uppercase; white-space:nowrap }}
.ico {{ flex:none; display:block }}
.ico.dot {{ width:52px; height:52px; border-radius:50%; background:var(--rec); box-shadow:0 0 0 9px rgba(232,38,44,.25) }}
.ico.tri {{ width:0; height:0; border-left:48px solid var(--clay); border-top:29px solid transparent; border-bottom:29px solid transparent; margin-left:6px }}
.what {{ margin-top:10px; margin-bottom:26px; font:700 34px/1.1 'Archivo'; font-stretch:90% }}
.dark .what {{ color:var(--mute) }} .light .what {{ color:var(--clay-lo) }}
.card {{ margin-top:auto; background:#FFF8EE; border-radius:24px; padding:18px 18px 12px; display:flex; flex-direction:column; align-items:center }}
.light .card {{ box-shadow:0 0 0 4px var(--ink) }}
.qrbox {{ position:relative; width:{qrw}px; height:{qrw}px }}
.qr {{ width:100%; height:100%; display:block }}
.badge {{ position:absolute; left:50%; top:50%; width:{int(qrw*.2)}px; height:{int(qrw*.2)}px; transform:translate(-50%,-50%);
          border-radius:50%; background:var(--ink); box-shadow:0 0 0 {int(qrw*.022)}px #FFF8EE; display:flex; align-items:center; justify-content:center }}
.badge .bdot {{ width:44%; height:44%; border-radius:50%; background:var(--rec) }}
.badge .btri {{ width:0; height:0; margin-left:9%; border-left:{int(qrw*.065)}px solid var(--clay-hi); border-top:{int(qrw*.04)}px solid transparent; border-bottom:{int(qrw*.04)}px solid transparent }}
.cta {{ margin-top:10px; font:900 30px/1 'Archivo'; font-stretch:72%; letter-spacing:.06em; text-transform:uppercase; color:var(--ink) }}
ol {{ list-style:none; margin-top:auto; padding-top:26px !important; min-height:196px; display:flex; flex-direction:column; gap:12px; align-self:stretch; padding:0 8px }}
li {{ display:flex; align-items:center; gap:14px; text-align:left; font:700 27px/1.1 'Archivo'; font-stretch:90% }}
li b {{ flex:none; width:40px; height:40px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; font:700 20px/1 'JetBrains Mono' }}
.dark li b {{ background:var(--cream); color:var(--ink) }} .light li b {{ background:var(--ink); color:var(--cream) }}
.smp {{ display:inline-flex; vertical-align:middle; background:#fff; border-radius:10px; padding:7px 11px; margin:-6px 0 -4px 6px; box-shadow:0 0 0 2px var(--ink) }}
.smp img {{ height:34px; width:auto; display:block }}
li small {{ display:block; margin-top:6px; font:500 21px/1.15 'Archivo'; opacity:.8 }}
.foot .smp {{ margin:0 0 0 10px; padding:6px 10px; box-shadow:none }} .foot .smp img {{ height:22px }}
.foot {{ align-items:center }}
.foot {{ margin-top:26px; padding-bottom:4px; display:flex; justify-content:space-between; font:500 19px/1.3 'JetBrains Mono';
         letter-spacing:.14em; text-transform:uppercase; color:var(--mute) }}
.foot em {{ font-style:normal; color:var(--cream) }}
.foot .web {{ font:900 34px/1 'Archivo'; font-stretch:72%; letter-spacing:.04em; text-transform:none; color:var(--cream) }}
.foot .web em {{ color:var(--ink) }}
</style></head><body><div class="c"><div class="bg"></div>
<div class="pad">
  <header><img class="mark" src="{mark}" alt="Urban Playground">
    <div><div class="kick">Urban Playground · Muscat</div><h1><span>Your game</span><span>on camera</span></h1></div></header>
  <p class="sub">Two codes. <b>No app.</b> Pick the one you need.</p>
  <div class="duo">{panels}</div>
  <div class="foot"><span class="web">urbanpadel<em>.om</em></span><span>Powered by<span class="smp"><img src="{smp}" alt="SaveMyPlay"></span></span></div>
</div></div></body></html>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "both-poster.html")
    open(p, "w").write(both_page())
    print("wrote", os.path.relpath(p, HERE))
    urls = {}
    for name, S in SIGNS.items():
        urls[name] = S["url"]
        for kind in SIZES:
            p = os.path.join(OUT, f"{name}-{kind}.html")
            open(p, "w").write(page(name, kind))
            print("wrote", os.path.relpath(p, HERE))
    json.dump(urls, open(os.path.join(OUT, "urls.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
