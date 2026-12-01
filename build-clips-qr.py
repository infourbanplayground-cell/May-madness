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

House look, as urbanpadel.om: the club mark, Urban Orange #F56530 on court
black, the floodlit court, Archivo condensed + JetBrains Mono. No volume art,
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
    return n, f'<svg class="qr" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><g fill="#0A0C12">{rects}</g></svg>'


FONTS = None


def page(name, kind):
    global FONTS
    FONTS = FONTS or bundle()
    S = SIGNS[name]
    W, H = SIZES[kind]
    story = kind == "story"
    n, svg = qr_svg(S["url"])
    court = data_url(os.path.join(HERE, "brand/landing/hero-court.jpg"), "image/jpeg")
    mark = data_url(os.path.join(HERE, "brand/clips-qr/source/up-mark.png"), "image/png")
    top, bot = (220, 210) if story else (96, 80)     # Instagram chrome / reply bar
    qrw = 470 if story else 500
    steps = "".join(f'<div class="st"><b>{i}</b><div><h3>{t}</h3><p>{d}</p></div></div>'
                    for i, (t, d) in enumerate(S["steps"], 1))
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{name} {kind}</title><style>
{FONTS}
* {{ box-sizing:border-box; margin:0; padding:0 }}
html,body {{ width:{W}px; height:{H}px; background:#0A0C12; overflow:hidden }}
.c {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; color:#F4F6FA; font-family:'Archivo',sans-serif }}
.bg {{ position:absolute; left:0; right:0; top:0; height:{int(H*.62)}px; background:url({court}) center 40%/cover; opacity:.85 }}
.wash {{ position:absolute; inset:0; background:
   radial-gradient(ellipse 80% 40% at 70% 6%, rgba(245,101,48,.22), transparent 60%),
   linear-gradient(180deg, rgba(10,12,18,.35) 0%, rgba(10,12,18,.70) 28%, #0A0C12 58%); }}
.grid {{ position:absolute; inset:0; opacity:.5; background:
   linear-gradient(rgba(245,101,48,.05) 1px, transparent 1px) 0 0/54px 54px,
   linear-gradient(90deg, rgba(245,101,48,.05) 1px, transparent 1px) 0 0/54px 54px; }}
/* the viewfinder: four orange corners, the camera this sign is about */
.vf {{ position:absolute; inset:{top - 50 if story else 38}px 38px {bot - 50 if story else 38}px; pointer-events:none }}
.vf i {{ position:absolute; width:96px; height:96px; border:0 solid #F56530 }}
.vf i:nth-child(1) {{ left:0; top:0; border-width:6px 0 0 6px }}
.vf i:nth-child(2) {{ right:0; top:0; border-width:6px 6px 0 0 }}
.vf i:nth-child(3) {{ left:0; bottom:0; border-width:0 0 6px 6px }}
.vf i:nth-child(4) {{ right:0; bottom:0; border-width:0 6px 6px 0 }}
.pad {{ position:absolute; inset:{top}px 88px {bot}px; display:flex; flex-direction:column }}
.row {{ display:flex; align-items:center; justify-content:space-between }}
.mark {{ height:{140 if story else 128}px; width:auto; display:block }}
.pill {{ display:inline-flex; align-items:center; gap:14px; padding:14px 26px 14px 22px; border-radius:999px;
         background:#F4F6FA; color:#0A0C12; font:700 30px/1 'JetBrains Mono'; letter-spacing:.14em }}
.dot {{ width:22px; height:22px; border-radius:50%; background:#E8262C; box-shadow:0 0 0 5px rgba(232,38,44,.22) }}
.tri {{ width:0; height:0; border-left:20px solid #F56530; border-top:12px solid transparent; border-bottom:12px solid transparent }}
.kick {{ margin-top:{36 if story else 34}px; font:700 24px/1 'JetBrains Mono'; letter-spacing:.24em; color:#F56530; text-transform:uppercase }}
h1 {{ margin-top:16px; font-weight:900; font-stretch:72%; font-size:{150 if story else 150}px; line-height:.92; text-transform:uppercase }}
h1 span {{ display:block; white-space:nowrap }}
h1 span + span {{ color:#F56530 }}
.lede {{ margin-top:22px; max-width:820px; font:500 30px/1.32 'Archivo'; font-stretch:100%; color:#C9CED8 }}
.main {{ margin-top:{40 if story else 44}px; display:flex; {"flex-direction:column; align-items:center; gap:36px" if story else "gap:44px; align-items:center"} }}
.card {{ flex:none; background:#F4F6FA; border-radius:30px; padding:26px 26px 18px; display:flex; flex-direction:column; align-items:center;
         box-shadow:0 0 0 6px #F56530, 0 30px 60px rgba(0,0,0,.6) }}
.qrbox {{ position:relative; width:{qrw}px; height:{qrw}px }}
.qr {{ width:100%; height:100%; display:block }}
.badge {{ position:absolute; left:50%; top:50%; width:{int(qrw*.19)}px; height:{int(qrw*.19)}px; transform:translate(-50%,-50%);
          border-radius:50%; background:#0A0C12; box-shadow:0 0 0 {int(qrw*.022)}px #F4F6FA; display:flex; align-items:center; justify-content:center }}
.badge .bdot {{ width:44%; height:44%; border-radius:50%; background:#E8262C }}
.badge .btri {{ width:0; height:0; margin-left:9%; border-left:{int(qrw*.06)}px solid #F56530; border-top:{int(qrw*.036)}px solid transparent; border-bottom:{int(qrw*.036)}px solid transparent }}
.cta {{ margin-top:14px; font:900 36px/1 'Archivo'; font-stretch:72%; letter-spacing:.06em; text-transform:uppercase; color:#0A0C12 }}
.steps {{ display:flex; flex-direction:column; gap:{30 if story else 34}px; {"width:100%; flex-direction:row; justify-content:space-between" if story else ""} }}
.st {{ display:flex; gap:18px; align-items:flex-start; {"flex:1; flex-direction:column; align-items:center; text-align:center" if story else ""} }}
.st b {{ flex:none; display:inline-flex; width:58px; height:58px; border-radius:50%; align-items:center; justify-content:center;
         background:#F56530; color:#0A0C12; font:700 30px/1 'JetBrains Mono' }}
.st h3 {{ font-weight:900; font-stretch:72%; font-size:{40 if story else 44}px; line-height:1; text-transform:uppercase }}
.st p {{ margin-top:6px; font:500 23px/1.25 'Archivo'; color:#AEB5C2; max-width:{300 if story else 330}px }}
.foot {{ margin-top:auto; padding-bottom:6px; display:flex; justify-content:space-between; align-items:flex-end;
         font:500 20px/1.3 'JetBrains Mono'; letter-spacing:.14em; text-transform:uppercase; color:#8B95A7 }}
.foot em {{ font-style:normal; color:#F56530 }}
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


def main():
    os.makedirs(OUT, exist_ok=True)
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
