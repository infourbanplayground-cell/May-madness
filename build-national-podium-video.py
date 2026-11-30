"""THE PODIUM — the owner's four prize-giving posters as one 1080x1920 film
(owner, 30 Nov 2026: "slide show or video ... use the deeper red").

The posters are the owner's own art (brand/national/podium/) and are shown
whole, full-bleed — nothing is typed over them. Everything this film adds sits
on the app's OXBLOOD ground (appBg / appDeep in national-season.json), the
"deeper red", never the posters' paper:

  0  56 NATIONAL SERIES · THE PODIUM      oxblood title card
  1  3RD   poster, pushing in
  2  2ND   poster, pushing in
  3  AND THE CHAMPION                     oxblood, the beat before the hit
  4  1ST   poster, lands on the score's stamp (the stop is just before it)
  5  the three together, then the sign-off

Six scenes because build-national-omani-audio.py is built on six and puts its
stop and stamp on the fifth. Cuts between posters are an oxblood Omani-arch
wipe rising from the floor. Every motion is a pure function of t
(window.__seek), so ops/record-national-draw.mjs can scrub it.

  python3.13 build-national-podium-video.py
  CUT=$SP/national-podium.cut.json python3.13 build-national-omani-audio.py
  PAGE=national-podium.html NAME=national-podium node ops/record-national-draw.mjs
"""
import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
CFG = json.load(open(os.path.join(HERE, "national-season.json"), encoding="utf-8"))
P = CFG["palette"]
OX, OXD = P["appBg"], P["appDeep"]
D = os.path.join(HERE, "brand/national/podium")


def img(name):
    return "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(D, name), "rb").read()).decode()


def band():
    return "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "brand/national/masar-band.png"), "rb").read()).decode()


def mark():
    return "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "brand/national/up-logo-national.png"), "rb").read()).decode()


SCENES = [0.00, 1.70, 4.30, 6.90, 8.10, 11.20]
DUR = 14.60
HERO = [0.00, 1.70, 4.30, 6.90, 8.10, 11.20]

PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><style>@@BUNDLE@@
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background:@@OX@@}
#stage{position:absolute;inset:0;overflow:hidden;background:radial-gradient(110% 70% at 50% 40%,@@OX@@ 0%,@@OXD@@ 100%)}
.sc{position:absolute;inset:0;display:none}
.poster{position:absolute;inset:0;background-repeat:no-repeat;background-color:@@OXD@@}
.card{display:none;flex-direction:column;align-items:center;justify-content:center;padding:220px 80px 260px;text-align:center}
.trim{position:absolute;left:36px;right:36px;height:56px;border-radius:28px;background:url(@@BAND@@) repeat-x;background-size:auto 56px}
.trim.t{top:18px}.trim.b{bottom:18px}
.d{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;line-height:.92;color:@@IVORY@@;text-transform:uppercase;white-space:nowrap;padding:0 .06em}
.k{font-family:'JetBrains Mono',monospace;font-weight:700;letter-spacing:.3em;color:@@ROSE@@;font-size:34px;white-space:nowrap}
.plate{background:@@IVORY@@;color:@@OX@@;border-radius:16px;padding:12px 40px 22px}
#s0 img{width:180px;height:auto;margin-bottom:60px}
#s0 .d1{font-size:150px;margin-top:34px}#s0 .d2{font-size:150px;margin-top:26px}
#s3 .d1{font-size:120px;margin-top:34px}#s3 .d2{font-size:190px;margin-top:26px}
.sign{position:absolute;left:0;right:0;bottom:250px;display:flex;flex-direction:column;align-items:center;gap:18px}
.sign .d{font-size:70px}.sign .k{color:@@IVORY@@}
.signbg{position:absolute;left:0;right:0;bottom:0;height:640px;background:linear-gradient(to bottom,rgba(82,11,18,0),@@OXD@@ 55%)}
#wipe{position:absolute;left:-10%;width:120%;height:2400px;background:@@OX@@;border-radius:50% 50% 0 0/22% 22% 0 0;border-top:14px solid @@IVORY@@;z-index:7;pointer-events:none;top:2000px}
#flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:8;pointer-events:none}
</style></head><body><div id="stage">
<section class="sc card" id="s0"><div class="trim t"></div><div class="trim b"></div>
  <img src="@@MARK@@" alt="" data-in="0"><div class="k" data-in="1">56 NATIONAL SERIES · VOL.9</div>
  <div class="d d1" data-in="2">THE</div><div class="d d2 plate" data-in="3">PODIUM</div></section>
<section class="sc" id="s1"><div class="poster" data-img="@@P3@@"></div></section>
<section class="sc" id="s2"><div class="poster" data-img="@@P2@@"></div></section>
<section class="sc card" id="s3"><div class="trim t"></div><div class="trim b"></div>
  <div class="k" data-in="0">NINE NIGHTS LATER</div>
  <div class="d d1" data-in="1">AND THE</div><div class="d d2 plate" data-in="2">CHAMPION</div></section>
<section class="sc" id="s4"><div class="poster" data-img="@@P1@@"></div></section>
<section class="sc" id="s5"><div class="poster" data-img="@@PODIUM@@"></div><div class="signbg" data-in="0"></div>
  <div class="sign"><div class="d" data-in="1">THANK YOU, MUSCAT</div><div class="k" data-in="2">@@HOST@@</div></div></section>
<div id="wipe"></div><div id="flash"></div></div>
<script>
const DUR = @@DUR@@, SCENES = @@SCENES@@, HERO = @@HERO@@;
window.__dur = DUR; window.__scenes = SCENES; window.__hero = HERO;
const S = [...document.querySelectorAll('.sc')];
document.querySelectorAll('.poster').forEach(p => p.style.backgroundImage = `url(${p.dataset.img})`);
const ease = x => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const PUSH = { s1: [50, 40, 50, 90], s2: [50, 40, 50, 90], s4: [50, 40, 50, 95], s5: [50, 20, 50, 30] };  // x0,y0,x1,y1 %
window.__seek = t => {
  let k = 0; SCENES.forEach((s, i) => { if (t >= s) k = i; });
  const lt = t - SCENES[k], len = (k + 1 < SCENES.length ? SCENES[k + 1] : DUR) - SCENES[k];
  S.forEach((el, i) => el.style.display = i === k ? (el.classList.contains('card') ? 'flex' : 'block') : 'none');
  const sc = S[k];
  sc.querySelectorAll('[data-in]').forEach(el => {
    const n = +el.dataset.in, at = sc.id === 's5' ? 1.4 + n * 0.25 : n * 0.13, p = ease((lt - at) / 0.3);
    el.style.opacity = p; el.style.transform = sc.id === 's5' ? `translateY(${(1 - p) * 40}px)` : `scale(${1.3 - 0.3 * p})`;
  });
  const po = sc.querySelector('.poster');
  if (po) {  // Ken Burns as BACKGROUND motion: the poster fills the frame and pushes in
    const u = lt / len, [x0, y0, x1, y1] = PUSH[sc.id], z = (sc.id === 's4' ? 108 - 8 * ease(lt / 0.5) : 100) + 4 * u;
    po.style.backgroundSize = `${z}% auto`;
    po.style.backgroundPosition = `${x0 + (x1 - x0) * u}% ${y0 + (y1 - y0) * u}%`;
  }
  // the arch wipe: rises over the last 0.35s of a scene, covers the cut, clears in 0.3s
  const nxt = SCENES.find(s => s > t), prv = SCENES[k];
  let y = 2000;
  if (nxt !== undefined && nxt - t < 0.35) y = 2000 - 2400 * ease(1 - (nxt - t) / 0.35);
  else if (k > 0 && lt < 0.3) y = -400 - 2000 * ease(lt / 0.3);
  document.getElementById('wipe').style.top = y + 'px';
  let kick = 0; HERO.forEach(h => { const d = t - h; if (d >= 0 && d < 0.4) kick = Math.max(kick, 1 - d / 0.4); });
  document.getElementById('stage').style.transform = `scale(${1 + 0.03 * kick})`;
  document.getElementById('flash').style.opacity = (k === 4 ? 0.55 : 0.18) * Math.max(0, 1 - lt / 0.12);
};
Promise.all([...document.fonts].map(f => f.load().catch(() => null))).then(() => document.fonts.ready).then(() => {
  S.forEach(el => el.style.display = 'flex');
  document.querySelectorAll('.d').forEach(el => {
    let fs = parseFloat(getComputedStyle(el).fontSize);
    while (el.scrollWidth > 920 && fs > 40) { fs -= 2; el.style.fontSize = fs + 'px'; }
  });
  window.__seek(0); window.__ready = true;
});
</script></body></html>"""


def main():
    rep = {"@@BUNDLE@@": bundle(), "@@OX@@": OX, "@@OXD@@": OXD, "@@IVORY@@": P["ivory"], "@@ROSE@@": P["rose"],
           "@@BAND@@": band(), "@@MARK@@": mark(), "@@HOST@@": CFG["host"],
           "@@P3@@": img("p3-qusai.jpg"), "@@P2@@": img("p2-hassan.jpg"), "@@P1@@": img("p1-hamed.jpg"),
           "@@PODIUM@@": img("podium.jpg"),
           "@@DUR@@": json.dumps(DUR), "@@SCENES@@": json.dumps(SCENES), "@@HERO@@": json.dumps(HERO)}
    s = PAGE
    for a, b in rep.items():
        s = s.replace(a, b)
    assert "@@" not in s
    out = os.path.join(SP, "national-podium.html")
    open(out, "w", encoding="utf-8").write(s)
    json.dump({"dur": DUR, "scenes": SCENES, "hero": HERO, "wav": os.path.join(SP, "video", "national-podium.wav")},
              open(os.path.join(SP, "national-podium.cut.json"), "w"))
    print(f"-> {out} ({len(s) // 1024}KB), {DUR}s")


main()
