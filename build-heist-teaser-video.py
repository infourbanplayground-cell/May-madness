"""MUSCAT HEIST — the TEASER (owner, 1 Dec 2026: "a video teaser for Muscat
Heist — use the images, the new features, make it super cool").

Not the launch film (build-heist-video.py, which argues the season). This one
SHOWS what is new, in the owner's own pictures, on a GSAP timeline scrubbed
frame by frame (the gsap skill's Rule 1: paused, driven by window.__seek):

  0.0  NOW LOADING MUSCAT    the loading poster, a progress bar, the logo lands
  3.0  NINE NIGHTS           one painting a beat, EP code + title; then THE CREW,
                             the real Heist portraits snapping into a wall
 10.0  THE LOOT              four knockout cards dealt in a fan (THE JOB ->
                             THE SCORE), then the five rank cards unlocking
 15.0  THE TAKE              the pool counting up, 2X on the last two nights
 19.0  THE ASK               a stop, then night one, the time, the venue, the link

Five scenes because build-heist-audio.py is built on five (its stop sits just
before the fifth). Every figure is read from heist-season.json — the pool is
DERIVED and asserted, the doubles must be the last two nights, the rank names
and lines are `milestones` — and the faces are the Heist portraits (`/players/`
on the server, fetched to $SP/portraits), ordered by National's final table.

  scp 'urbanpadel:/var/www/heist.urbanpadel.om/public/players/*.jpg' $SP/portraits/
  python3.13 build-heist-teaser-video.py
  CUT=$SP/heist-teaser.cut.json python3.13 build-heist-audio.py
  PAGE=heist-teaser.html NAME=heist-teaser node record-heist-video.mjs
"""
import base64
import datetime
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
ART = os.path.join(HERE, "brand/heist/art")
GS = os.path.join(HERE, "brand/vendor/gsap-3.15.1")

POOL = S["voucher"] * 2 * S["sessions"] + sum(S["seasonPrizes"])
assert POOL == 412, POOL
NIGHTS = [datetime.date.fromisoformat(d) for d in S["nights"]]
assert len(NIGHTS) == S["sessions"] == len(S["episodes"])
if NIGHTS[0] <= datetime.date(2026, 12, 2) is False:
    pass
if datetime.date.today() > NIGHTS[0]:
    raise SystemExit("night one has been played — a teaser for it is stale")
assert sorted(S["doubleNights"]) == [d.isoformat() for d in NIGHTS[-2:]], "the doubles are no longer the last two nights"
FIRST = NIGHTS[0].strftime("%a %-d %b").upper()
DBL = " · ".join(d.strftime("%a %-d %b").upper() for d in NIGHTS[-2:])


def uri(path):
    ext = path.rsplit(".", 1)[1]
    mime = {"jpg": "image/jpeg", "webp": "image/webp", "png": "image/png"}[ext]
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def art(name):
    """the 1200px WebP where one exists — a 1080 frame needs no more"""
    stem = name.rsplit(".", 1)[0]
    w = os.path.join(ART, stem + "-1200.webp")
    return uri(w if os.path.exists(w) else os.path.join(ART, name))


def faces(n=16):
    st = json.load(open(os.path.join(SP, "na-final-st.json")))
    have = {f[:-4] for f in os.listdir(os.path.join(SP, "portraits"))}
    ids = [r["id"] for r in st["table"] if r["id"] in have][:n]
    if len(ids) < n:
        raise SystemExit(f"only {len(ids)} portraits — fetch them to $SP/portraits")
    out = []
    for pid in ids:
        try:
            from PIL import Image
            import io
            im = Image.open(os.path.join(SP, "portraits", pid + ".jpg")).convert("RGB")
            im.thumbnail((360, 450))
            b = io.BytesIO(); im.save(b, "JPEG", quality=84)
            out.append("data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode())
        except ImportError:
            out.append(uri(os.path.join(SP, "portraits", pid + ".jpg")))
    return out


BPM = 120
SCENES = [0.0, 3.0, 10.0, 15.0, 19.0]
DUR = 23.0
MONTAGE = [3.0 + 0.5 * k for k in range(9)] + [7.5]
DEAL = [10.5, 11.0, 11.5, 12.0]
HERO = [0.9, 3.0, 7.5] + DEAL + [12.7, 15.0, 16.9, 19.0]
CUT = os.path.join(SP, "heist-teaser.cut.json")
OUT = os.path.join(SP, "heist-teaser.html")

LOOT = [("THE JOB", "QUARTER-FINAL", "#F6EAD3", "#0F1B2B", "art-ep03-courts.jpg"),
        ("INSIDE MAN", "SEMI-FINAL", "#FF7A3D", "#FFFFFF", "art-ep04-four.jpg"),
        ("GETAWAY", "FINALIST", "linear-gradient(135deg,#FF2D78,#FF4F8B 45%,#FFB36B)", "#FFFFFF", "art-ep07-rail.jpg"),
        ("THE SCORE", "CHAMPION", "linear-gradient(135deg,#FFC24A,#FF7A3D 50%,#FFC24A)", "#0F1B2B", "art-ep09-walkout.jpg")]
RANKC = ["linear-gradient(90deg,#5A6B80,#B9C6D3)", "linear-gradient(90deg,#2E7BD6,#7CC4FF)",
         "linear-gradient(90deg,#5B2A9E,#9B6BE8)", "linear-gradient(90deg,#C2185B,#FF4F8B 50%,#FFB36B)",
         "linear-gradient(90deg,#111,#3A2A08 40%,#FFC24A)"]


def build():
    eps = S["episodes"]
    dbl = set(S["doubleNights"])
    mont = "".join(
        f'<div class="ep" id="ep{k}"><div class="plate" id="pl{k}" style="background-image:url({art(e["art"])});background-position:{e.get("artPos", "center")}"></div>'
        f'<div class="eptag"><span class="mono">{e["code"]} · {NIGHTS[k].strftime("%a %-d %b").upper()}</span>'
        f'{"<b class=x2>2X</b>" if S["nights"][k] in dbl else ""}</div>'
        f'<div class="eptitle hl fit"><span class="fitspan">{html.escape(e["title"].upper())}</span></div></div>'
        for k, e in enumerate(eps))
    wall = "".join(f'<div class="face" style="background-image:url({f})"></div>' for f in faces())
    cards = "".join(
        f'<div class="card" id="card{i}" style="--rim:{rim}"><div class="cimg" style="background-image:url({art(a)})"></div>'
        f'<div class="cfoot" style="background:{rim};color:{ink}"><b>{name}</b><span>{sub}</span></div>'
        f'{"<div class=sheen></div>" if i == 3 else ""}</div>'
        for i, (name, sub, rim, ink, a) in enumerate(LOOT))
    ranks = "".join(
        f'<div class="rank" id="rank{i}" style="background:{RANKC[i]}"><i>LV{i + 1}</i><b>{html.escape(m["name"].upper())}</b><span>{m["need"]} PTS</span></div>'
        for i, m in enumerate(S["milestones"]))
    logo = uri(os.path.join(HERE, "brand/heist/logo-v2/heist-logo.webp"))
    star = ('<svg viewBox="0 0 24 24"><path d="M12 2l2.9 6.3 6.9.7-5.2 4.6 1.5 6.8L12 17l-6.1 3.4 1.5-6.8L2.2 9l6.9-.7z" '
            'fill="{f}" stroke="#07070B" stroke-width="1.6" stroke-linejoin="round"/></svg>')
    STARS = "".join(f'<span style="position:relative;display:inline-block">{star.format(f="rgba(246,234,211,.25)")}'
                    f'<span class="on" style="position:absolute;inset:0">{star.format(f="#FFC24A")}</span></span>' for _ in range(5))
    gsap = "\n".join(open(os.path.join(GS, f)).read() for f in ("gsap.min.js", "SplitText.min.js", "CustomEase.min.js"))

    body = f"""
<div id="stage">
<section class="scene" id="s1">
  <div class="presents mono" id="presents">URBAN PLAYGROUND PRESENTS</div>
  <div class="panel plate" id="pn0" style="background-image:url({art('art-crew-ferrari.jpg')})"></div>
  <div class="panel plate" id="pn1" style="background-image:url({art('art-crew-ferrari.jpg')})"></div>
  <div class="panel plate" id="pn2" style="background-image:url({art('art-crew-ferrari.jpg')})"></div>
  <img class="logo" id="logo1" src="{logo}" alt="">
  <div class="mission" id="s1a"><div class="kick mono">{S['volumeLabel']} · {S['month'].upper()} {S['year']}</div>
    <div class="hl fit gta" id="s1h"><span class="fitspan">NINE NIGHTS. ONE JOB.</span></div></div>
  <div class="loading" id="loading"><span class="mono">{S['loadingLabel']}</span><i class="spin" id="spin"></i></div>
</section>
<section class="scene" id="s2">{mont}
  <div class="crew" id="crew"><div class="wall">{wall}</div><div class="hud" id="hud"><span class="mono">MOST WANTED</span><div class="stars">{STARS}</div></div><div class="crewscrim"></div>
    <div class="crewband" id="crewband"><span class="fitspan">THE CREW IS IN</span></div>
    <div class="crewsub mono" id="crewsub">YOUR FACE · YOUR CARD · MOST WANTED</div></div>
</section>
<section class="scene" id="s3">
  <div class="plate dim" id="pl-loot" style="background-image:url({art('art-ep06-trio.jpg')})"></div><div class="scrim heavy"></div>
  <div class="blk top" id="lootA"><div class="kick mono">NEW THIS SEASON</div><div class="hl fit"><span class="fitspan">COLLECT THE LOOT</span></div></div>
  <div class="fan">{cards}</div>
  <div class="cap" id="lootcap">REACH THE KNOCKOUT · GET DEALT A CARD · WIN AND IT UPGRADES</div>
  <div class="blk top" id="rankA"><div class="kick mono">KEEP PLAYING</div><div class="hl fit"><span class="fitspan">UNLOCK THE RANKS</span></div></div>
  <div class="ranks">{ranks}</div>
  <div class="cap" id="rankcap">SEASON POINTS UNLOCK A CARD AT EVERY LEVEL</div>
</section>
<section class="scene" id="s4">
  <div class="plate dim" id="pl-take" style="background-image:url({art('art-ep05-smash.jpg')});background-position:center 30%"></div><div class="scrim heavy"></div>
  <div class="blk" id="take"><div class="kick mono">THE TAKE</div>
    <div class="pool"><span>OMR</span><b id="poolnum">0</b></div>
    <div class="cap2">{S['voucher']} OMR VOUCHERS TO EVERY NIGHT'S CHAMPIONS</div></div>
  <div class="ring" id="ring1"></div><div class="ring" id="ring2"></div><div class="stamp" id="x2"><b>2X</b></div>
  <div class="blk" id="dbl"><div class="hl fit"><span class="fitspan">THE LAST TWO PAY DOUBLE</span></div><div class="kick mono">{DBL}</div></div>
</section>
<section class="scene" id="s5">
  <div class="plate" id="pl-ask" style="background-image:url({art('art-ep08-crew.jpg')});background-position:center 40%"></div><div class="scrim ask"></div>
  <img class="logo" id="logo5" src="{logo}" alt="">
  <div class="blk" id="ask"><div class="kick mono">MISSION 01 · {html.escape(S["episodes"][0]["title"].upper())}</div>
    <div class="hl fit huge gta" id="askdate"><span class="fitspan">{FIRST}</span></div>
    <div class="line">{S['time']} · {html.escape(S['venue'].upper())}</div>
    <div class="line pink">BRING A PARTNER · {S['entry']} OMR</div>
    <div class="url mono">{S['host']}</div></div>
</section>
<div id="flash"></div>
</div>"""

    style = bundle() + """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0F1B2B}
#stage{position:absolute;inset:0;overflow:hidden;background:#0F1B2B}
.scene{position:absolute;inset:0;overflow:hidden;display:none}
.plate{position:absolute;inset:0;background-size:cover;background-repeat:no-repeat;background-position:center;filter:saturate(1.25)}
.plate.dim{filter:saturate(1.1) brightness(.55)}
.scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,27,43,.75) 0%,rgba(15,27,43,.1) 30%,rgba(15,27,43,.2) 55%,rgba(15,27,43,.92) 85%)}
.scrim.heavy{background:linear-gradient(180deg,rgba(15,27,43,.88),rgba(15,27,43,.6) 50%,rgba(15,27,43,.95))}
.scrim.ask{background:linear-gradient(180deg,rgba(15,27,43,.85) 0%,rgba(15,27,43,.35) 35%,rgba(15,27,43,.92) 62%)}
.mono{font-family:'JetBrains Mono',monospace;font-weight:700;letter-spacing:.22em}
.hl{font-family:'Archivo',sans-serif;font-variation-settings:'wdth' 72,'wght' 900;text-transform:uppercase;color:#F6EAD3;
  font-size:170px;line-height:.92;white-space:nowrap;text-align:center;text-shadow:0 6px 30px rgba(0,0,0,.45)}
.hl .fitspan{display:inline-block;padding:0 .04em}
.hl.pink{color:#FF2D78}.hl.huge{font-size:230px}
.kick{font-size:30px;color:#FFB36B;text-align:center;margin-bottom:22px}
.blk{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}
.blk.top{top:230px}
#s1{background:#07070B}
.presents{position:absolute;left:0;right:0;top:900px;text-align:center;font-size:30px;color:#F6EAD3}
.panel{position:absolute;left:0;right:0;height:420px;background-size:cover;filter:saturate(1.35) contrast(1.08)}
#pn0{top:175px;clip-path:polygon(0 0,100% 0,100% 82%,0 100%)}
#pn1{top:525px;clip-path:polygon(0 18%,100% 0,100% 100%,0 82%)}
#pn2{top:875px;clip-path:polygon(0 0,100% 18%,100% 100%,0 100%)}
.gta{color:#FFC24A;-webkit-text-stroke:12px #07070B;paint-order:stroke fill;text-shadow:0 10px 0 #07070B}
.hl{paint-order:stroke fill}
.mission{position:absolute;left:0;right:0;top:1345px;display:flex;flex-direction:column;align-items:center}
.mission .hl{font-size:150px}
.loading{position:absolute;right:48px;top:1590px;display:flex;align-items:center;gap:22px;padding:14px}
.loading span{font-size:24px;color:#F6EAD3}
.spin{width:46px;height:46px;border-radius:50%;border:6px solid rgba(246,234,211,.2);border-top-color:#FF2D78;border-right-color:#FF7A3D}
.hud{position:absolute;right:56px;top:180px;display:flex;flex-direction:column;align-items:flex-end;gap:8px;z-index:4}
.hud .mono{font-size:22px;color:#F6EAD3;background:rgba(7,7,11,.7);padding:6px 12px;border-radius:6px}
.stars{display:flex;gap:8px}
.stars svg{width:52px;height:52px}
.stars .on{opacity:0}
.shot{position:absolute;left:0;right:0;top:640px;height:608px;overflow:hidden;box-shadow:0 0 0 4px #FF2D78,0 30px 80px rgba(0,0,0,.6)}
.shot .tag{position:absolute;left:24px;top:22px;font-size:24px;color:#F6EAD3;background:rgba(15,27,43,.75);padding:8px 16px;border-radius:8px}
.bar{position:absolute;left:0;right:0;bottom:0;height:10px;background:rgba(15,27,43,.6)}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#FF2D78,#FF7A3D)}
.logo{position:absolute;left:50%;width:760px;margin-left:-380px}
#logo1{top:430px;width:820px;margin-left:-410px;filter:drop-shadow(0 14px 0 rgba(7,7,11,.85))}


.ep{position:absolute;inset:0;opacity:0}
.eptag{position:absolute;left:0;right:0;top:1270px;display:flex;justify-content:center;align-items:center;gap:22px}
.eptag span{font-size:30px;color:#F6EAD3;background:rgba(15,27,43,.7);padding:10px 20px;border-radius:10px}
.x2{font:900 40px 'Archivo';font-variation-settings:'wdth' 72,'wght' 900;background:#FFC24A;color:#0F1B2B;padding:4px 18px 6px;border-radius:10px}
.eptitle{position:absolute;left:0;right:0;top:1360px;font-size:190px}
.ep::after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,27,43,.5),rgba(15,27,43,0) 25%,rgba(15,27,43,0) 55%,rgba(15,27,43,.92) 80%);z-index:0}
.ep .plate{z-index:0}.ep .eptag,.ep .eptitle{z-index:1}
.crew{position:absolute;inset:0;opacity:0;background:#0F1B2B}
.wall{position:absolute;left:30px;top:300px;width:1020px;display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.face{aspect-ratio:4/5;border-radius:16px;background-size:cover;background-position:center 0%;border:3px solid rgba(255,45,120,.5)}
.crewscrim{position:absolute;left:0;right:0;top:760px;height:420px;background:linear-gradient(180deg,rgba(15,27,43,0),rgba(15,27,43,.9) 35%,rgba(15,27,43,.9) 65%,rgba(15,27,43,0))}
.crewband{position:absolute;left:40px;right:40px;top:880px;transform:rotate(-3deg);border-radius:18px;background:linear-gradient(90deg,#FF2D78,#FF7A3D);
  font-family:'Archivo';font-variation-settings:'wdth' 72,'wght' 900;font-size:150px;color:#0F1B2B;text-align:center;padding:6px 0 14px;white-space:nowrap}
.crewsub{position:absolute;left:0;right:0;top:1100px;text-align:center;font-size:28px;color:#F6EAD3}
.fan{position:absolute;left:0;right:0;top:520px;height:960px}
.card{position:absolute;left:50%;top:0;width:300px;height:450px;margin-left:-150px;border-radius:24px;padding:8px;background:var(--rim);
  box-shadow:0 30px 60px rgba(0,0,0,.55);overflow:hidden;transform-origin:50% 50%}
.cimg{position:absolute;inset:8px 8px 104px 8px;border-radius:18px;background-size:cover;background-position:center}
.cfoot{position:absolute;left:8px;right:8px;bottom:8px;height:88px;border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center}
.cfoot b{font:900 40px 'Archivo';font-variation-settings:'wdth' 72,'wght' 900;line-height:1}
.cfoot span{font:700 18px 'JetBrains Mono',monospace;letter-spacing:.2em;margin-top:6px}
.sheen{position:absolute;inset:0;border-radius:24px;background:linear-gradient(110deg,transparent 40%,rgba(255,255,255,.8) 50%,transparent 60%) no-repeat;background-size:300% 100%;background-position:120% 0}
.cap{position:absolute;left:60px;right:60px;top:1500px;text-align:center;font:800 40px 'Archivo';font-variation-settings:'wdth' 85,'wght' 800;color:#F6EAD3;line-height:1.2}
.ranks{position:absolute;left:110px;right:110px;top:560px;display:flex;flex-direction:column;gap:22px}
.rank{height:136px;border-radius:68px;display:flex;align-items:center;gap:26px;padding:0 44px;color:#fff;box-shadow:0 16px 36px rgba(0,0,0,.45)}
.rank i{font:700 30px 'JetBrains Mono',monospace;font-style:normal;opacity:.85}
.rank b{flex:1;font:900 72px 'Archivo';font-variation-settings:'wdth' 72,'wght' 900;line-height:1}
.rank span{font:700 28px 'JetBrains Mono',monospace}
#take{top:420px}
.pool{display:flex;align-items:baseline;gap:20px;font-family:'Archivo';font-variation-settings:'wdth' 72,'wght' 900;color:#7CE38B;-webkit-text-stroke:10px #07070B;paint-order:stroke fill;text-shadow:0 10px 0 #07070B}
.pool b{font-size:360px;line-height:.9}.pool span{font-size:110px;color:#7CE38B}
.cap2{margin-top:26px;font:800 38px 'Archivo';font-variation-settings:'wdth' 85,'wght' 800;color:#F6EAD3;text-align:center}
.stamp{position:absolute;left:50%;top:1040px;width:300px;height:300px;margin-left:-150px;border-radius:50%;background:#FFC24A;display:grid;place-items:center;
  box-shadow:0 0 0 10px rgba(255,194,74,.25)}
.stamp b{font:900 170px 'Archivo';font-variation-settings:'wdth' 72,'wght' 900;color:#0F1B2B}
.ring{position:absolute;left:50%;top:1190px;width:300px;height:300px;border-radius:50%;border:8px solid #FFC24A;transform:translate(-50%,-50%);opacity:0}
#dbl{top:1400px}#dbl .hl{font-size:120px}#dbl .kick{margin:22px 0 0}
#logo5{top:190px;width:700px;margin-left:-350px}
#ask{top:760px}
.line{font:900 70px 'Archivo';font-variation-settings:'wdth' 72,'wght' 900;color:#F6EAD3;margin-top:18px;white-space:nowrap}
.line.pink{color:#FF2D78}
.url{margin-top:40px;font-size:34px;color:#0F1B2B;background:#F6EAD3;padding:16px 34px;border-radius:40px}
#flash{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none;z-index:50}
"""

    js = """<script>%(gsap)s</script><script>
const DUR = %(dur)s, SCENES = %(scenes)s, HERO = %(hero)s, MONT = %(mont)s, DEAL = %(deal)s, POOL = %(pool)s;
window.__dur = DUR; window.__scenes = SCENES; window.__hero = HERO;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const scenes = $$('.scene');
function fitAll() {
  for (const el of $$('.fit')) {
    const span = el.querySelector('.fitspan'); let fs = parseFloat(getComputedStyle(el).fontSize);
    while (span.getBoundingClientRect().width > 940 && fs > 40) { fs -= 2; el.style.fontSize = fs + 'px'; }
  }
  const band = $('#crewband'), bs = band.querySelector('.fitspan'); let f2 = 150;
  while (bs.getBoundingClientRect().width > 900 && f2 > 40) { f2 -= 2; band.style.fontSize = f2 + 'px'; }
}
function build() {
  gsap.registerPlugin(SplitText, CustomEase);
  CustomEase.create('settle', 'M0,0 C0.16,1 0.3,1 1,1');
  const tl = gsap.timeline({ paused: true, defaults: { ease: 'expo.out' } });
  const reveal = (sel, at, st = 0.07, dir = 1) => {
    const s = SplitText.create(sel, { type: 'words', mask: 'words' });
    tl.from(s.words, { yPercent: 110, opacity: dir < 0 ? 0 : 1, duration: .7, stagger: st }, at);
  };
  // ── 1 · A GAME LOADING SCREEN ─────────────────────────────────────────
  tl.from('#presents', { opacity: 0, letterSpacing: '0.6em', duration: .5, ease: 'power2.out' }, 0.02);
  tl.to('#presents', { opacity: 0, duration: .12, ease: 'power2.in' }, 0.38);
  // three different shots of the one photo: by the car, the standing pair, the crouching row
  const PX = [16, 72, 62], PY = ['38%%', '30%%', '84%%'], Z = [2.1, 2.1, 1.6], FROM = [-1100, 1100, -1100];
  [0, 1, 2].forEach(i => {
    tl.from('#pn' + i, { x: FROM[i], duration: .45, ease: 'expo.out' }, 0.4 + i * .14);
    kb(tl, '#pn' + i, Z[i], Z[i] + .14, 0.4, 2.6, PX[i], PX[i] + (i === 1 ? -3 : 3), PY[i]);
  });
  tl.fromTo('#logo1', { scale: 2.2, opacity: 0, rotation: -10 }, { scale: 1, opacity: 1, rotation: -4, duration: .45, ease: 'back.out(1.6)' }, 1.0);
  tl.from('#s1a .kick', { opacity: 0, y: 10, duration: .3 }, 1.35);
  tl.from('#s1h .fitspan', { scale: .3, opacity: 0, duration: .4, ease: 'back.out(1.8)' }, 1.45);
  tl.from('#loading', { opacity: 0, x: 30, duration: .3 }, 0.6);
  tl.to('#spin', { rotation: 360 * 4, duration: 2.4, ease: 'none' }, 0.6);
  tl.to('#s1 .panel, #logo1, #s1a, #loading', { y: -60, opacity: 0, duration: .14, ease: 'power2.in' }, 2.86);
  // ── 2 · NINE NIGHTS, then THE CREW ─────────────────────────────────────
  $$('.ep').forEach((ep, k) => {
    const t0 = MONT[k];
    tl.set(ep, { opacity: 1 }, t0);
    kb(tl, '#pl' + k, 1.16, 1.04, t0, .5, k %% 2 ? 46 : 54, 50);
    tl.from(ep.querySelector('.eptitle .fitspan'), { yPercent: 60, opacity: 0, duration: .3 }, t0);
    tl.from(ep.querySelector('.eptag'), { opacity: 0, y: 12, duration: .25 }, t0 + .05);
    const x2 = ep.querySelector('.x2'); if (x2) tl.from(x2, { scale: 2.4, opacity: 0, duration: .3, ease: 'back.out(2)' }, t0 + .12);
    tl.set(ep, { opacity: 0 }, MONT[k + 1]);
  });
  tl.set('#crew', { opacity: 1 }, 7.5);
  tl.from('.face', { scale: .2, opacity: 0, rotation: () => gsap.utils.random(-14, 14, 1), duration: .45, ease: 'back.out(1.6)',
    stagger: { each: .045, from: 'random' } }, 7.5);
  tl.fromTo('#crewband', { clipPath: 'inset(0 100%% 0 0)' }, { clipPath: 'inset(0 0%% 0 0)', duration: .5 }, 8.2);
  tl.from('#crewsub', { opacity: 0, y: 10, duration: .4 }, 8.6);
  tl.from('#hud', { opacity: 0, y: -10, duration: .3 }, 7.6);
  tl.to('#hud .on', { opacity: 1, duration: .08, stagger: .16 }, 7.8);
  tl.fromTo('#hud .stars', { scale: 1 }, { scale: 1.0, duration: .01 }, 8.7);
  tl.to('#crew .wall', { y: -30, duration: 2.5, ease: 'none' }, 7.5);
  tl.to('#crew', { opacity: 0, duration: .14, ease: 'power2.in' }, 9.86);
  // ── 3 · THE LOOT, then THE RANKS ───────────────────────────────────────
  kb(tl, '#pl-loot', 1.12, 1.0, 10, 5);
  tl.from('#lootA .kick', { opacity: 0, y: 10, duration: .4 }, 10.05); reveal('#lootA .fitspan', 10.1, .06);
  const ANG = [-4, 3, 3, -4], X = [-168, 168, -168, 168], Y = [0, 10, 470, 480];
  $$('.card').forEach((c, i) => {
    tl.set(c, { x: X[i], y: Y[i], rotation: ANG[i] * 5, scale: .2, opacity: 0 }, 0);
    tl.to(c, { rotation: ANG[i], scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.7)' }, DEAL[i]);
  });
  tl.to('#card3', { y: 454, duration: .35, ease: 'back.out(2)' }, 12.25);
  tl.fromTo('#card3 .sheen', { backgroundPosition: '120%% 0' }, { backgroundPosition: '-20%% 0', duration: .7, ease: 'power2.inOut' }, 12.3);
  tl.from('#lootcap', { opacity: 0, y: 12, duration: .4 }, 11.3);
  tl.to('#lootA, .fan, #lootcap', { y: -80, opacity: 0, duration: .16, ease: 'power2.in' }, 12.55);
  tl.from('#rankA .kick', { opacity: 0, y: 10, duration: .4 }, 12.7); reveal('#rankA .fitspan', 12.72, .06);
  tl.set('.ranks', { display: 'none' }, 0); tl.set('.ranks', { display: 'flex' }, 12.79);
  tl.from('.rank', { xPercent: 110, duration: .5, stagger: .2 }, 12.8);
  tl.fromTo('#rank4', { boxShadow: '0 16px 36px rgba(0,0,0,.45)' }, { boxShadow: '0 0 0 8px rgba(255,194,74,.55), 0 16px 60px rgba(255,194,74,.6)', duration: .35 }, 13.9);
  tl.from('#rankcap', { opacity: 0, y: 12, duration: .4 }, 13.6);
  tl.to('#rankA, .ranks, #rankcap', { y: -80, opacity: 0, duration: .14, ease: 'power2.in' }, 14.86);
  // ── 4 · THE TAKE ───────────────────────────────────────────────────────
  kb(tl, '#pl-take', 1.14, 1.02, 15, 4);
  tl.from('#take .kick', { opacity: 0, y: 10, duration: .4 }, 15.05);
  tl.from('.pool', { scale: .7, opacity: 0, duration: .5, ease: 'back.out(1.6)' }, 15.1);
  const cnt = { v: 0 };
  tl.to(cnt, { v: POOL, duration: 1.3, ease: 'power3.out', onUpdate: () => { $('#poolnum').textContent = Math.round(cnt.v); } }, 15.1);
  tl.from('.cap2', { opacity: 0, y: 12, duration: .4 }, 16.2);
  tl.fromTo('#x2', { scale: 3.2, opacity: 0, rotation: -25 }, { scale: 1, opacity: 1, rotation: -8, duration: .45, ease: 'back.out(1.8)' }, 16.9);
  ['#ring1', '#ring2'].forEach((r, i) => tl.fromTo(r, { width: 300, height: 300, opacity: .9 }, { width: 780, height: 780, opacity: 0, duration: .9, ease: 'power2.out' }, 16.95 + i * .14));
  reveal('#dbl .fitspan', 17.15, .05); tl.from('#dbl .kick', { opacity: 0, y: 10, duration: .4 }, 17.5);
  tl.to('#take, #x2, #dbl', { y: -80, opacity: 0, duration: .14, ease: 'power2.in' }, 18.74);
  // ── 5 · THE ASK ────────────────────────────────────────────────────────
  kb(tl, '#pl-ask', 1.2, 1.04, 19, 4);
  tl.fromTo('#logo5', { scale: 1.5, opacity: 0, filter: 'blur(16px)' }, { scale: 1, opacity: 1, filter: 'blur(0px)', duration: .6, ease: 'back.out(1.4)' }, 19.02);
  tl.from('#ask .kick', { opacity: 0, y: 10, duration: .4 }, 19.4);
  reveal('#askdate .fitspan', 19.45, .08);
  tl.from('#ask .line', { opacity: 0, y: 18, duration: .45, stagger: .25 }, 20.0);
  tl.fromTo('#ask .url', { clipPath: 'inset(0 100%% 0 0 round 40px)' }, { clipPath: 'inset(0 0%% 0 0 round 40px)', duration: .6 }, 20.7);
  // a white frame on every hero hit, a third of the way up and gone in 0.1s
  HERO.forEach(h => tl.fromTo('#flash', { opacity: .3 }, { opacity: 0, duration: .1, ease: 'none', immediateRender: false }, h));
  tl.set({}, {}, DUR);
  return tl;
}
// KEN BURNS AS BACKGROUND MOTION (CLAUDE.md, the final-round film): a scaled
// child overflows its box and the recorder reads that, correctly, as clipping.
// Each plate's cover size is worked out from the painting's own pixels, and the
// zoom is written into background-size.
const NAT = new Map();
async function measurePlates() {
  for (const p of $$('.plate')) {
    const m = /url\\("?(data:[^")]+)/.exec(p.style.backgroundImage); const im = new Image(); im.src = m[1];
    await im.decode(); NAT.set(p, [im.naturalWidth, im.naturalHeight]);
  }
}
function kb(tl, sel, z0, z1, at, dur, x0 = 50, x1 = 50, y = null) {
  const p = $(sel), [w, h] = NAT.get(p), r = p.getBoundingClientRect(), base = Math.max(r.width / w, r.height / h) * w;
  const st = { z: z0, x: x0 }, yy = y || (p.style.backgroundPosition.split(' ')[1] || '50%%');
  const put = () => { p.style.backgroundSize = `${base * st.z}px auto`; p.style.backgroundPosition = `${st.x}%% ${yy}`; };
  tl.fromTo(st, { z: z0, x: x0 }, { z: z1, x: x1, duration: dur, ease: 'none', onUpdate: put, immediateRender: false }, at);
  tl.call(put, null, at);
}
let TL;
window.__seek = t => {
  let k = 0; SCENES.forEach((s, i) => { if (t >= s) k = i; });
  scenes.forEach((el, i) => el.style.display = i === k ? 'block' : 'none');
  TL.seek(t, false);
};
scenes.forEach(el => el.style.display = 'block');
Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(async () => {
  fitAll(); await measurePlates(); TL = build(); window.__seek(0); window.__ready = true;
});
</script>""" % {"gsap": gsap, "dur": DUR, "scenes": json.dumps(SCENES), "hero": json.dumps(HERO),
                "mont": json.dumps(MONTAGE), "deal": json.dumps(DEAL), "pool": POOL}

    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — teaser</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "bpm": BPM, "scenes": SCENES, "hero": HERO, "montage": MONTAGE,
               "wav": os.path.join(SP, "video", "heist-teaser.wav")}, open(CUT, "w"))
    print(f"built {OUT}  {len(page) / 1024:.0f}KB  {DUR:.0f}s  night one {FIRST}, doubles {DBL}, pool {POOL}")


build()
