# -*- coding: utf-8 -*-
"""THE CLIPS QR — a sign for the courts and a story, in Muscat Heist's voice.

Scanning it opens the club's SaveMyPlay highlights page (highlightsUrl in
national-season.json — the facility, not the volume, so the code keeps working
after December). Press the court's button after a point, the clip lands there.

  python3.13 build-heist-clips-qr.py && node ops/render-heist-clips-qr.mjs

Writes brand/heist/clips-qr/{poster,story}.html; the renderer makes the PNGs,
the print PDF, and DECODES the QR out of every rendered PNG — a code that
looks right and does not scan is the one failure this sign can have.
"""
import base64, json, os, sys

import segno

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ops"))
from font_bundle import bundle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "brand", "heist", "clips-qr")
NA = json.load(open(os.path.join(HERE, "national-season.json")))
HE = json.load(open(os.path.join(HERE, "heist-season.json")))
URL = NA["highlightsUrl"]
assert URL.startswith("https://savemyplay.com/facility/"), URL


def data_url(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def qr_svg():
    # H: 30% recovery, which is what lets the play badge sit in the middle
    q = segno.make(URL, error="h", boost_error=False)
    m = q.matrix
    n = len(m)
    rects = "".join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>'
                    for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return n, q.version, (f'<svg class="qr" viewBox="0 0 {n} {n}" shape-rendering="crispEdges">'
                          f'<g fill="#0B1230">{rects}</g></svg>')


def page(kind):
    W, H = (1080, 1527) if kind == "poster" else (1080, 1920)
    n, ver, svg = qr_svg()
    art = data_url(os.path.join(HERE, "brand/heist/art/art-load-grid.jpg"), "image/jpeg")
    logo = data_url(os.path.join(HERE, "brand/heist/heist-logo.webp"), "image/webp")
    fonts = bundle() + "\n" + bundle(os.path.join(HERE, "brand", "heist", "fonts"))
    story = kind == "story"
    qrw = 470 if not story else 540
    top = 150 if not story else 230      # Instagram draws its own chrome over ~170px
    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>
{fonts}
* {{ box-sizing:border-box; margin:0; padding:0 }}
html,body {{ width:{W}px; height:{H}px; background:#0B1230; overflow:hidden }}
.c {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; color:#F6EAD3;
      font-family:'Barlow',sans-serif; }}
.bg {{ position:absolute; inset:0; background:url({art}) center 30%/cover; filter:saturate(1.25); }}
.wash {{ position:absolute; inset:0; background:
   linear-gradient(180deg, rgba(11,18,48,.55) 0%, rgba(11,18,48,.80) 30%, rgba(11,18,48,.93) 60%, #0B1230 100%); }}
.pad {{ position:absolute; inset:{top}px 64px {top - 20 if story else 60}px; display:flex; flex-direction:column; align-items:center; }}
.logo {{ width:{300 if story else 250}px; display:block; filter:drop-shadow(0 10px 24px rgba(0,0,0,.5)); }}
.kick {{ margin-top:{30 if story else 22}px; font:700 26px/1 'Barlow'; letter-spacing:.32em; color:#FF8A3D; text-transform:uppercase; }}
h1 {{ margin-top:14px; font-family:'Archivo'; font-weight:900; font-variation-settings:'wdth' 72,'wght' 900;
      font-size:{138 if story else 118}px; line-height:.86; text-transform:uppercase; text-align:center; letter-spacing:.005em;
      color:#F6EAD3; text-shadow:0 6px 0 #FF2D78, 0 14px 30px rgba(0,0,0,.55); }}
h1 span {{ display:block; white-space:nowrap }}
.card {{ margin-top:{44 if story else 30}px; background:#F6EAD3; border-radius:34px; padding:28px 28px 22px;
         box-shadow:0 0 0 6px #FF2D78, 0 30px 60px rgba(0,0,0,.55); display:flex; flex-direction:column; align-items:center; }}
.qrbox {{ position:relative; width:{qrw}px; height:{qrw}px; }}
.qr {{ width:100%; height:100%; display:block }}
.badge {{ position:absolute; left:50%; top:50%; width:{int(qrw*.2)}px; height:{int(qrw*.2)}px; transform:translate(-50%,-50%);
          border-radius:50%; background:#FF2D78; box-shadow:0 0 0 {int(qrw*.022)}px #F6EAD3; display:flex; align-items:center; justify-content:center; }}
.badge i {{ display:block; width:0; height:0; margin-left:{int(qrw*.016)}px;
            border-left:{int(qrw*.062)}px solid #F6EAD3; border-top:{int(qrw*.038)}px solid transparent; border-bottom:{int(qrw*.038)}px solid transparent; }}
.scan {{ margin-top:18px; font:800 30px/1 'Barlow'; letter-spacing:.2em; color:#0B1230; text-transform:uppercase; }}
.steps {{ margin-top:{50 if story else 34}px; width:100%; display:grid; grid-template-columns:repeat(3,1fr); gap:18px; }}
.st {{ text-align:center }}
.st b {{ display:inline-flex; width:58px; height:58px; border-radius:50%; align-items:center; justify-content:center;
         background:#FF2D78; color:#fff; font:800 30px/1 'Barlow'; }}
.st h3 {{ margin-top:12px; font-family:'Archivo'; font-variation-settings:'wdth' 72,'wght' 900; font-weight:900;
          font-size:40px; line-height:1; text-transform:uppercase; color:#F6EAD3; }}
.st p {{ margin-top:8px; font:500 22px/1.22 'Barlow'; color:#C9CFE6; }}
.foot {{ margin-top:auto; padding-bottom:10px; font:600 22px/1.3 'Barlow'; letter-spacing:.24em; color:#8E97BF; text-transform:uppercase; text-align:center }}
.foot em {{ font-style:normal; color:#FF4F8B }}
</style></head><body><div class="c" data-qr-modules="{n}" data-qr-version="{ver}">
<div class="bg"></div><div class="wash"></div>
<div class="pad">
  <img class="logo" src="{logo}" alt="Urban Playground · Muscat Heist">
  <div class="kick">Instant replay</div>
  <h1><span>Watch your</span><span>clips</span></h1>
  <div class="card"><div class="qrbox">{svg}<div class="badge"><i></i></div></div>
    <div class="scan">Scan to watch</div></div>
  <div class="steps">
    <div class="st"><b>1</b><h3>Press</h3><p>the button on your court after a big point</p></div>
    <div class="st"><b>2</b><h3>Scan</h3><p>this code with your phone camera</p></div>
    <div class="st"><b>3</b><h3>Watch</h3><p>the point again, and send it to the group</p></div>
  </div>
  <div class="foot">SaveMyPlay · Urban Playground <em>Muscat</em></div>
</div></div></body></html>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    for k in ("poster", "story"):
        p = os.path.join(OUT, f"{k}.html")
        open(p, "w").write(page(k))
        print("wrote", os.path.relpath(p, HERE))
    open(os.path.join(OUT, "URL.txt"), "w").write(URL + "\n")
    print("qr ->", URL)


if __name__ == "__main__":
    main()
