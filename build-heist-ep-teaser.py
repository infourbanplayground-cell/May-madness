# -*- coding: utf-8 -*-
"""Muscat Heist — the NEXT-EPISODE teaser, 1080x1920, 19.5s.

The owner, 5 Dec 2026 ("Episode 2 teaser. Not about the rankings but focus
more on players. Use different pictures. Cutout make it better."). So nothing
in it is a table or a points figure: it is the PEOPLE from the night just
played, cut out of their Heist portraits and stood on the screen.

   0.0  the open     the next episode's own painting, EP.0N · <TITLE>, the date
   3.5  last mission the last night's champions, cut out, side by side
   7.0  the crew     MEET THE CREW, then ten players one a beat — each name
                     huge BEHIND the player, the card they were dealt under
  12.5  the line-up  everybody who played, assembling row by row like a team
                     photo: "N WALKED IN"
  16.0  the ask      the date, the time, bring a partner, the link

Five scenes, because build-heist-audio.py is built on five (its stop sits just
before the fifth); the montage hits land on the ten crew cuts.

THE CUT-OUTS are made by ISNet (rembg's `isnet-general-use.onnx`, run with
onnxruntime by ops/heist-cutouts.py), from the 4:5 Heist portraits on
/players/. The bottom 12% of every portrait is cropped before use: several
carry the player's name painted on a banner there, and it reads as a second,
different caption under ours.

The paintings are the ones NO earlier Heist film used (the launch teaser had
ep03-ep09 and the Ferrari crew; the live film ep04/07/08 and night one's):
the next episode's own scene, the last episode's, and the loading posters.

Every card name is read off the stored bracket (the loot tiers: THE SCORE,
GETAWAY, INSIDE MAN, THE JOB). It REFUSES to build if the last night's final
has no winner, or the next night is not in the future.

  STATE=<state.json> CUTS=<dir of <id>.png> python3.13 build-heist-ep-teaser.py
  CUT=$SP/heist-ep-teaser.cut.json python3.13 build-heist-audio.py
  PAGE=heist-ep-teaser.html NAME=heist-ep02-teaser WAV=heist-ep-teaser.wav node record-heist-video.mjs
"""
import base64
import datetime
import html
import io
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "heist-ep-teaser.html")
CUTJ = os.path.join(SP, "heist-ep-teaser.cut.json")
ART = os.path.join(HERE, "brand", "heist", "art")

W, H = 1080, 1920
BPM = 120.0
SPB = 60.0 / BPM
SCENES = [0.0, 3.5, 7.0, 12.5, 16.0]
DUR = 19.5
HERO = list(SCENES)
BEATS = [round(k * SPB, 3) for k in range(int(DUR / SPB))]
MONTAGE = [round(7.5 + k * SPB, 3) for k in range(10)]   # ten players, one a beat
WORDS = ["ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN",
         "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN"]
# the ten in the crew cut, by name — one per team, the knockout and the group
# stage alternating so the order reads as a roll call and not as a table
CAST = ["Asaad al Waili", "Eathar", "Zak S", "Faris Namaani", "Mohammed Siyabi",
        "Nawaf Wahaibi", "Hamed Amri", "Sha", "Qusai", "Majdi"]
TIER = {"final_win": "THE SCORE", "final": "GETAWAY", "sf": "INSIDE MAN", "qf": "THE JOB"}
# a duotone per crew cut, from the logo and the app: pink, orange, gold, violet
TINTS = ["#FF2D78", "#FF7A2F", "#FFC24A", "#8B5CF6", "#FF4F8B"]


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def art(name):
    p = os.path.join(ART, name[:-4] + "-1200.webp")
    return durl(p, "image/webp") if os.path.exists(p) else durl(os.path.join(ART, name), "image/jpeg")


def cut(path, w):
    """The cut-out at the width it is drawn, banner cropped, haze taken out of the alpha."""
    im = Image.open(path).convert("RGBA")
    im = im.crop((0, 0, im.width, int(im.height * 0.88)))
    a = im.getchannel("A").point(lambda v: 0 if v < 24 else min(255, int((v - 24) * 255 / 200)))
    # the feet dissolve: a cut-out ends at the portrait's crop, and a hard
    # horizontal edge across a row of them reads as a stack of photographs
    fade = Image.linear_gradient("L").resize((im.width, im.height))
    fade = fade.point(lambda v: 255 if v < 255 * 0.78 else int(255 * (1 - (v / 255 - 0.78) / 0.22)))
    from PIL import ImageChops
    im.putalpha(ImageChops.multiply(a, fade))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def first(name):
    w = (name or "?").split()
    return w[0] if len(w) == 1 or len(w[0]) > 3 else " ".join(w[:2])


def main():
    S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
    st = json.load(open(os.environ.get("STATE") or os.path.join(SP, "he-ep2.json")))
    st = st.get("state", st)
    cdir = os.environ.get("CUTS") or os.path.join(SP, "ep02", "cut")
    today = datetime.date.today().isoformat()
    nights = S["nights"]
    # the next night is the first one after today; the last night is the one before it
    k = next((i for i, d in enumerate(nights) if d > today), None)
    if os.environ.get("NEXT"):
        k = nights.index(os.environ["NEXT"])
    if k is None or k == 0:
        raise SystemExit("no played night to tease the next one from")
    nxt, prev = nights[k], nights[k - 1]
    if nxt <= today and not os.environ.get("ANYDAY"):
        raise SystemExit(f"{nxt} is not in the future — a teaser for it is stale")
    ep, pep = S["episodes"][k], S["episodes"][k - 1]
    sess = next((s for s in st["sessions"] if s["date"] == prev), None)
    if not sess or not sess.get("teams"):
        raise SystemExit(f"{prev} has no teams")
    br = sess.get("bracket") or {}
    fin = br.get("final") or {}
    if not fin.get("winner"):
        raise SystemExit(f"{prev}'s final has no winner yet")

    by = {p["id"]: p for p in st["players"]}
    nm = lambda pid: (by.get(pid) or {}).get("name", "?")
    team = {t["id"]: t for t in sess["teams"]}
    tier = {}
    for m in br.get("qf") or []:
        if m.get("winner"):
            tier[m["team2Id"] if m["winner"] == "team1" else m["team1Id"]] = TIER["qf"]
    for m in br.get("sf") or []:
        if m.get("winner"):
            tier[m["team2Id"] if m["winner"] == "team1" else m["team1Id"]] = TIER["sf"]
    champ = fin["team1Id"] if fin["winner"] == "team1" else fin["team2Id"]
    tier[champ] = TIER["final_win"]
    tier[fin["team2Id"] if fin["winner"] == "team1" else fin["team1Id"]] = TIER["final"]
    of = {}
    for t in sess["teams"]:
        for pid in (t["p1Id"], t["p2Id"]):
            of[pid] = t

    def tag(pid):
        t = of[pid]
        return f"{pep['code']} · " + (tier.get(t["id"]) or f"GROUP {t.get('group') or '?'}")

    have = lambda pid: os.path.exists(os.path.join(cdir, pid + ".png"))
    players = [pid for t in sorted(sess["teams"], key=lambda t: (t.get("group") or "", t["id"]))
               for pid in (t["p1Id"], t["p2Id"])]
    missing = [nm(p) for p in players if not have(p)]
    if missing:
        raise SystemExit("no cut-out for " + ", ".join(missing) + " — run ops/heist-cutouts.py")

    ct = team[champ]
    champs = [ct["p1Id"], ct["p2Id"]]
    byname = {nm(p).lower(): p for p in players}
    cast = []
    for n in os.environ.get("CAST", "|".join(CAST)).split("|"):
        pid = byname.get(n.lower())
        if not pid:
            raise SystemExit(f"{n} did not play {prev}")
        if pid in champs:
            raise SystemExit(f"{n} is a champion — they have their own scene")
        cast.append(pid)
    if len(cast) != len(MONTAGE):
        raise SystemExit(f"the crew cut needs {len(MONTAGE)} players, CAST has {len(cast)}")

    esc = html.escape
    crew = [{"img": cut(os.path.join(cdir, p + ".png"), 1080), "name": first(nm(p)).upper(),
             "tag": tag(p), "tint": TINTS[i % len(TINTS)]} for i, p in enumerate(cast)]
    ch_img = [cut(os.path.join(cdir, p + ".png"), 760) for p in champs]
    ch_names = " & ".join(first(nm(p)).upper() for p in champs)
    score = fin.get("score") or {}
    line = [cut(os.path.join(cdir, p + ".png"), 300) for p in players]
    n_walk = len(players)
    nword = WORDS[n_walk] if n_walk < len(WORDS) else str(n_walk)
    date = datetime.date.fromisoformat(nxt)
    when = date.strftime("%a %-d %b").upper()
    hh, mm = map(int, S["time"].split(":"))
    clock = datetime.time(hh, mm).strftime("%-I:%M %p")
    dbl = nxt in S["doubleNights"]

    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    load = S["loadingArt"]
    plates = [("p0", art(ep["art"]), ep.get("artPos", "center"), 0),
              ("p1", art(pep["art"]), pep.get("artPos", "center"), 1),
              ("p2", art(load[1]["art"]), load[1].get("artPos", "center"), 2),
              ("p3", art(load[2]["art"]), load[2].get("artPos", "center"), 3),
              ("p4", art(ep["art"]), ep.get("artPos", "center"), 4)]
    stage = "".join(
        f'<div class="plate" id="{i}" data-scene="{s}" style="background-image:url({u});'
        f'background-position:{pos}"></div>' for i, u, pos, s in plates)

    # the line-up: three rows, back to front, overlapping like a team photo
    rows = [players[0:12], players[12:23], players[23:]]
    row_y = [600, 800, 1030]           # top of each row's cut-outs
    row_w = [250, 310, 390]            # drawn width of a cut-out in that row
    cells = []
    for r, ids in enumerate(rows):
        n = len(ids)
        span = W + row_w[r] * 0.35
        step = (span - row_w[r]) / max(1, n - 1)
        for j, pid in enumerate(ids):
            x = -row_w[r] * 0.175 + j * step
            cells.append(f'<div class="lu" data-row="{r}" data-j="{j}" style="left:{x:.0f}px;top:{row_y[r]}px;'
                         f'width:{row_w[r]}px;height:{round(row_w[r] * 1.1)}px;z-index:{2 + r};'
                         f'background-image:url({line[players.index(pid)]})"></div>')

    style = f"""
{bundle()}
:root{{--navy:#0F1B2B;--ink:#07040D;--sand:#F6EAD3;--peach:#FFB36B;--pink:#FF2D78;
  --gold:#FFC24A;--mist:#D8DEE8;--line:rgba(246,234,211,.28)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--navy);color:var(--sand);
  font-family:'Archivo',sans-serif;-webkit-font-smoothing:antialiased}}
#stage{{position:absolute;inset:0;overflow:hidden;z-index:0}}
.plate{{position:absolute;inset:0;background-size:cover;opacity:0;
  filter:saturate(1.22) contrast(1.06);will-change:transform,opacity}}
#scrim{{position:absolute;inset:0;z-index:1;pointer-events:none;
  background:linear-gradient(180deg,rgba(7,4,13,.78) 0,rgba(7,4,13,.45) 26%,rgba(7,4,13,.40) 50%,
  rgba(7,4,13,.80) 74%,rgba(7,4,13,.92) 100%)}}
#tint{{position:absolute;inset:0;z-index:1;pointer-events:none;opacity:0;mix-blend-mode:color}}
#flash{{position:absolute;inset:0;z-index:1;background:#FFF6E6;opacity:0;pointer-events:none}}
.bar{{position:absolute;left:0;right:0;height:0;background:var(--ink);z-index:8}}
#bt{{top:0}} #bb{{bottom:0}}
#grain{{position:absolute;inset:-40px;z-index:7;opacity:.10;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px;z-index:6}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:.92;color:var(--sand);
  text-shadow:0 2px 0 rgba(7,4,13,.35),0 0 40px rgba(7,4,13,.45)}}
.h em{{font-style:normal;color:var(--pink)}}
.fitspan{{display:inline-block;white-space:nowrap}}
.kick{{font-size:26px;color:var(--peach);text-shadow:0 1px 3px rgba(7,4,13,.9)}}
.logo{{display:block;margin:0 auto;height:auto}}
.pill{{display:inline-flex;align-items:center;gap:14px;padding:14px 30px;border-radius:999px;
  background:var(--pink);color:var(--ink);font-family:'JetBrains Mono',monospace;font-weight:700;
  font-size:30px;letter-spacing:.14em;text-transform:uppercase}}
.pill.gold{{background:var(--gold)}}
/* a cut-out: a plain box with the picture in it, no children, so nothing it
   does can read as text clipped by its container */
.co{{position:absolute;background-repeat:no-repeat;background-size:100% auto;background-position:center top;
  will-change:transform,opacity}}
/* 1 · the open */
#s1k{{top:260px}}
#s1logo{{top:400px}} #s1logo img{{width:760px}}
#s1t{{top:1030px;font-size:170px}}
#s1d{{top:1300px}}
/* 2 · last mission */
#s2k{{top:220px}}
#s2b{{top:280px;font-size:150px}}
#c1{{left:-40px;top:620px;width:760px;height:1310px;filter:drop-shadow(0 0 26px rgba(255,194,74,.55))}}
#c2{{left:360px;top:660px;width:760px;height:1310px;filter:drop-shadow(0 0 26px rgba(255,194,74,.55))}}
#s2fade{{position:absolute;left:0;right:0;bottom:0;height:560px;z-index:5;
  background:linear-gradient(180deg,rgba(7,4,13,0),rgba(7,4,13,.92) 62%)}}
#s2n{{top:1470px;font-size:92px}}
#s2t{{top:1600px}}
/* 3 · the crew */
#s3k{{top:200px}}
#s3big{{top:250px;font-size:250px;line-height:.86;z-index:2;color:transparent;
  -webkit-text-stroke:3px rgba(246,234,211,.85);text-shadow:none}}
#s3big.solid{{color:var(--sand);-webkit-text-stroke:0}}
#hero{{left:0;top:600px;width:1080px;height:1188px;z-index:3}}
#s3fade{{position:absolute;left:0;right:0;bottom:0;height:520px;z-index:4;
  background:linear-gradient(180deg,rgba(7,4,13,0),rgba(7,4,13,.88) 70%)}}
#s3shard{{position:absolute;left:-200px;right:-200px;top:820px;height:420px;z-index:2;opacity:.85;
  clip-path:polygon(0 30%,100% 0,100% 70%,0 100%)}}
#s3t{{top:1560px}}
/* 4 · the line-up */
#s4k{{top:220px}}
#s4b{{top:280px;font-size:200px}}
#s4c{{top:1540px;font-size:100px;color:var(--sand);text-shadow:0 2px 10px rgba(7,4,13,.9)}}
.lu{{position:absolute;background-repeat:no-repeat;background-size:100% auto;background-position:center top;
  filter:drop-shadow(0 10px 20px rgba(7,4,13,.6))}}
#s4fade{{position:absolute;left:0;right:0;bottom:0;height:520px;z-index:6;
  background:linear-gradient(180deg,rgba(7,4,13,0),rgba(7,4,13,.95))}}
/* 5 · the ask */
#s5logo{{top:210px}} #s5logo img{{width:600px}}
#s5k{{top:660px}}
#s5b{{top:720px;font-size:190px}}
#s5t{{top:900px;font-size:110px}}
#s5d{{top:1080px;font-size:88px}}
#s5c{{top:1210px;font-size:32px;color:var(--peach)}}
#s5p{{top:1330px}}
#s5f{{top:1490px;font-size:34px;color:var(--sand);letter-spacing:.12em}}
"""

    first_crew = crew[0]
    body = f"""
<div id="stage">{stage}</div>
<div id="scrim"></div><div id="tint"></div><div id="flash"></div>

<div class="scene" id="sc1">
  <div class="blk c mono kick" id="s1k">Next mission · {esc(ep['code'])} of {len(nights):02d}</div>
  <div class="blk" id="s1logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c h" id="s1t"><span class="fitspan">{esc(ep['title'].upper())}</span></div>
  <div class="blk c" id="s1d"><span class="pill">{when} · {clock}{' · 2X' if dbl else ''}</span></div>
</div>

<div class="scene" id="sc2">
  <div class="blk c mono kick" id="s2k">Last mission · {esc(pep['title'])}</div>
  <div class="blk c h" id="s2b"><span class="fitspan">CRACKED <em>IT.</em></span></div>
  <div class="co" id="c1" style="background-image:url({ch_img[0]})"></div>
  <div class="co" id="c2" style="background-image:url({ch_img[1]})"></div>
  <div id="s2fade"></div>
  <div class="blk c h" id="s2n"><span class="fitspan">{esc(ch_names)}</span></div>
  <div class="blk c" id="s2t"><span class="pill gold">{esc(pep['code'])} · THE SCORE{f" · {score.get('t1')}–{score.get('t2')}" if score else ''}</span></div>
</div>

<div class="scene" id="sc3">
  <div id="s3shard"></div>
  <div class="blk c mono kick" id="s3k">{esc(ep['code'])} · {esc(ep['title'])}</div>
  <div class="blk c h" id="s3big"><span class="fitspan" id="s3bn">MEET THE CREW</span></div>
  <div class="co" id="hero"></div>
  <div id="s3fade"></div>
  <div class="blk c" id="s3t"><span class="pill" id="s3tp">{esc(first_crew['tag'])}</span></div>
</div>

<div class="scene" id="sc4">
  <div class="blk c mono kick" id="s4k">{esc(pep['code'])} · {esc(pep['title'])}</div>
  <div class="blk c h" id="s4b"><span class="fitspan">{esc(nword)} <em>IN.</em></span></div>
  {''.join(cells)}
  <div id="s4fade"></div>
  <div class="blk c h" id="s4c"><span class="fitspan">WHO'S IN FOR <em>{esc(ep['code'])}?</em></span></div>
</div>

<div class="scene" id="sc5">
  <div class="blk" id="s5logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c mono kick" id="s5k">{esc(ep['code'])} of {len(nights):02d}</div>
  <div class="blk c h" id="s5b"><span class="fitspan">{esc(ep['title'].upper())}</span></div>
  <div class="blk c h" id="s5t"><span class="fitspan"><em>NEEDS YOU.</em></span></div>
  <div class="blk c h" id="s5d"><span class="fitspan">{when}</span></div>
  <div class="blk c mono" id="s5c">{clock} · {esc(S['venue'])}</div>
  <div class="blk c" id="s5p"><span class="pill">Bring a partner</span></div>
  <div class="blk c mono" id="s5f">{esc(S['host'])}</div>
</div>
<div class="bar" id="bt"></div><div class="bar" id="bb"></div><div id="grain"></div>
"""

    js = """
<script>
const DUR = %(dur)s, SCENES = %(scenes)s, BEATS = %(beats)s, HERO = %(hero)s, MONT = %(mont)s, CREW = %(crew)s;
window.__dur = DUR; window.__scenes = SCENES;
const E = id => document.getElementById(id);
const clamp = (x,a,b) => x < a ? a : x > b ? b : x;
const TRACK = 0.06;
const ease = u => 1 - Math.pow(1 - clamp(u,0,1), 3);
const back = u => { u = clamp(u,0,1); const c = 1.5; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
function enter(el, u, rise, track) {
  const e = ease(u);
  el.style.opacity = clamp(u * 1.6, 0, 1).toFixed(3);
  el.style.transform = 'translateY(' + ((1 - e) * (rise === undefined ? 30 : rise)).toFixed(2) + 'px)';
  if (track) for (const s of el.querySelectorAll('.fitspan')) s.style.letterSpacing = ((1 - e) * TRACK).toFixed(4) + 'em';
}
function energy(t) {
  let e = 0;
  for (const b of BEATS) {
    const u = (t - (b - 0.02)) / 0.28;
    if (u >= 0 && u <= 1) e = Math.max(e, Math.pow(1 - u, 3) * (HERO.includes(b) || MONT.includes(b) ? 1 : 0.4));
  }
  return clamp(e, 0, 1);
}
function fitAll() {
  const sc = [...document.querySelectorAll('.scene')];
  sc.forEach(el => el.style.display = 'block');
  for (const s of document.querySelectorAll('.fitspan')) {
    const box = s.closest('.blk'), room = box.clientWidth;
    const tgt = s.parentElement;
    let px = parseFloat(getComputedStyle(tgt).fontSize);
    if (room <= 0) throw new Error('fit: ' + box.id + ' has no width');
    const keep = s.textContent;
    s.style.letterSpacing = TRACK + 'em';
    // the crew headline carries every player's name in turn: one size per name
    if (s.id === 's3bn') {
      window.__crewPx = CREW.map(c => { s.textContent = c.name; let p = 250;
        tgt.style.fontSize = p + 'px';
        while (s.getBoundingClientRect().width > room && p > 10) { p -= 2; tgt.style.fontSize = p + 'px'; }
        return p; });
      s.textContent = keep; px = 170; tgt.style.fontSize = px + 'px';
    }
    while (s.getBoundingClientRect().width > room && px > 10) { px -= 2; tgt.style.fontSize = px + 'px'; }
    s.textContent = keep; s.style.letterSpacing = '';
    if (px <= 10) throw new Error('fit: ' + box.id + ' hit the floor');
  }
  window.__titlePx = parseFloat(E('s3big').style.fontSize) || 170;
  sc.forEach(el => el.style.display = 'none');
}
function sceneAt(t) { let i = 0; for (let k = 0; k < SCENES.length; k++) if (t >= SCENES[k]) i = k; return i; }
const plates = [...document.querySelectorAll('.plate')];
const lus = [...document.querySelectorAll('.lu')];

window.__seek = function (t) {
  t = clamp(t, 0, DUR);
  const i = sceneAt(t), t0 = SCENES[i], t1 = i + 1 < SCENES.length ? SCENES[i + 1] : DUR;
  const S = t - t0, e = energy(t);
  document.querySelectorAll('.scene').forEach((el, k) => el.style.display = k === i ? 'block' : 'none');

  plates.forEach((p, k) => {
    const on = +p.dataset.scene === i;
    p.style.opacity = on ? '1' : '0';
    if (!on) return;
    const u = clamp((t - t0) / (t1 - t0), 0, 1), dir = (k %% 2) ? 1 : -1;
    const z = 1.06 + 0.10 * u + 0.012 * e;
    p.style.transform = 'scale(' + z.toFixed(4) + ') translateX(' + (dir * 18 * u).toFixed(2) + 'px)';
  });

  let m = -1;
  if (i === 2) for (let k = 0; k < MONT.length; k++) if (t >= MONT[k]) m = k;
  const cutAge = Math.min(...[...SCENES, ...MONT].map(c => t >= c ? t - c : 99));
  E('flash').style.opacity = (cutAge < 0.067 ? 0.30 * (1 - cutAge / 0.067) : 0).toFixed(3);
  const bar = (i === 0 ? 120 * (1 - ease(S / 1.2)) : 0) + 24 * e;
  E('bt').style.height = E('bb').style.height = bar.toFixed(1) + 'px';
  E('grain').style.transform = 'translate(' + ((t * 137) %% 40 - 20).toFixed(1) + 'px,' + ((t * 91) %% 40 - 20).toFixed(1) + 'px)';
  E('tint').style.opacity = '0';
  const pulse = 1 + 0.05 * e;

  if (i === 0) {
    enter(E('s1k'), (S - 0.30) / 0.6, 14);
    const u = ease((S - 0.10) / 1.1);
    E('s1logo').style.opacity = clamp(((S - 0.10) / 1.1) * 1.4, 0, 1).toFixed(3);
    E('s1logo').style.transform = 'scale(' + (1.12 - 0.12 * u + 0.02 * e).toFixed(4) + ')';
    enter(E('s1t'), (S - 0.95) / 0.7, 36, true);
    enter(E('s1d'), (S - 1.60) / 0.5, 20);
    E('s1d').firstChild.style.transform = 'scale(' + pulse.toFixed(4) + ')';
  } else if (i === 1) {
    enter(E('s2k'), S / 0.5, 14);
    enter(E('s2b'), (S - 0.05) / 0.6, 36, true);
    // the two champions slide in from either side and keep drifting together
    const a = back((S - 0.15) / 0.7), b = back((S - 0.35) / 0.7);
    E('c1').style.opacity = clamp((S - 0.15) / 0.25, 0, 1).toFixed(3);
    E('c2').style.opacity = clamp((S - 0.35) / 0.25, 0, 1).toFixed(3);
    E('c1').style.transform = 'translateX(' + ((1 - a) * -420 - 14 * S).toFixed(1) + 'px) scale(' + (1 + 0.012 * S).toFixed(4) + ')';
    E('c2').style.transform = 'translateX(' + ((1 - b) * 420 + 14 * S).toFixed(1) + 'px) scale(' + (1 + 0.012 * S).toFixed(4) + ')';
    enter(E('s2n'), (S - 0.95) / 0.6, 30, true);
    enter(E('s2t'), (S - 1.35) / 0.5, 18);
    E('s2t').firstChild.style.transform = 'scale(' + pulse.toFixed(4) + ')';
  } else if (i === 2) {
    enter(E('s3k'), S / 0.4, 14);
    const big = E('s3big'), bn = E('s3bn'), hero = E('hero'), shard = E('s3shard');
    if (m < 0) {
      // MEET THE CREW, solid, before the first face
      bn.textContent = 'MEET THE CREW';
      big.classList.add('solid');
      big.style.fontSize = window.__titlePx + 'px';
      big.style.top = '560px';
      enter(big, (S - 0.02) / 0.35, 30, true);
      hero.style.opacity = '0'; shard.style.opacity = '0';
      E('s3t').style.opacity = '0';
      E('tint').style.opacity = '0';
    } else {
      const c = CREW[m], u = (t - MONT[m]) / 0.30, pe = back(u), dir = (m %% 2) ? 1 : -1;
      bn.textContent = c.name;
      big.classList.remove('solid');
      big.style.top = '250px';
      big.style.fontSize = window.__crewPx[m] + 'px';
      big.style.opacity = clamp(u * 2, 0, 1).toFixed(3);
      // the name drifts one way, the player the other: parallax, not a slide
      big.style.transform = 'translateX(' + (dir * (40 * (1 - ease(u)) - 10 * (t - MONT[m]))).toFixed(1) + 'px)';
      for (const s of big.querySelectorAll('.fitspan')) s.style.letterSpacing = '';
      hero.style.backgroundImage = 'url(' + c.img + ')';
      hero.style.opacity = clamp(u * 3, 0, 1).toFixed(3);
      hero.style.transform = 'translateX(' + (-dir * (160 * (1 - pe) - 16 * (t - MONT[m]))).toFixed(1) + 'px) scale(' + (1.04 - 0.04 * ease(u) + 0.01 * e).toFixed(4) + ')';
      shard.style.background = c.tint;
      shard.style.opacity = (0.85 * clamp(u * 2.5, 0, 1)).toFixed(3);
      shard.style.transform = 'translateX(' + (dir * 60 * (1 - ease(u))).toFixed(1) + 'px) rotate(' + (dir * -4) + 'deg)';
      E('tint').style.background = c.tint;
      E('tint').style.opacity = '0.38';
      E('s3tp').textContent = c.tag;
      E('s3t').style.opacity = clamp(u * 2, 0, 1).toFixed(3);
      E('s3t').style.transform = 'translateY(' + ((1 - ease(u)) * 18).toFixed(1) + 'px)';
    }
  } else if (i === 3) {
    enter(E('s4k'), S / 0.5, 14);
    enter(E('s4b'), (S - 0.05) / 0.6, 36, true);
    enter(E('s4c'), (S - 1.7) / 0.5, 24, true);
    // back row first, then the middle, then the front: the photo assembling
    for (const el of lus) {
      const r = +el.dataset.row, j = +el.dataset.j;
      const u = (S - 0.20 - r * 0.42 - (j %% 4) * 0.05 - j * 0.018) / 0.35;
      el.style.opacity = clamp(u * 2.4, 0, 1).toFixed(3);
      el.style.transform = 'translateY(' + ((1 - back(u)) * (90 + 40 * r)).toFixed(1) + 'px) scale(' + (1 + 0.006 * e).toFixed(4) + ')';
    }
  } else {
    const lu = ease(S / 0.9);
    E('s5logo').style.opacity = clamp(S / 0.6, 0, 1).toFixed(3);
    E('s5logo').style.transform = 'scale(' + (1.08 - 0.08 * lu + 0.015 * e).toFixed(4) + ')';
    enter(E('s5k'), (S - 0.25) / 0.5, 14);
    enter(E('s5b'), (S - 0.40) / 0.7, 36, true);
    enter(E('s5t'), (S - 0.75) / 0.6, 30, true);
    enter(E('s5d'), (S - 1.10) / 0.6, 30, true);
    enter(E('s5c'), (S - 1.40) / 0.5, 14);
    enter(E('s5p'), (S - 1.70) / 0.5, 18);
    E('s5p').firstChild.style.transform = 'scale(' + pulse.toFixed(4) + ')';
    enter(E('s5f'), (S - 2.00) / 0.5, 14);
  }
};
document.querySelectorAll('.scene').forEach(el => el.style.display = 'block');
Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => { fitAll(); window.__seek(0); window.__ready = true; });
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "beats": json.dumps(BEATS),
       "hero": json.dumps(HERO), "mont": json.dumps(MONTAGE), "crew": json.dumps(crew)}

    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — next episode</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "bpm": BPM, "scenes": SCENES, "beats": BEATS, "hero": HERO,
               "montage": MONTAGE, "wav": os.path.join(SP, "video", "heist-ep-teaser.wav")}, open(CUTJ, "w"))

    caps = os.path.join(HERE, "brand", "heist", "nights", f"ep{k + 1:02d}", "TEASER-CAPTION.txt")
    os.makedirs(os.path.dirname(caps), exist_ok=True)
    open(caps, "w", encoding="utf-8").write(
        f"""{S['name']} — {ep['code']} teaser
{'=' * 54}

— WHATSAPP / STORY —

{ep['code']} · {ep['title'].upper()} · {when}, {clock}{' · DOUBLE POINTS' if dbl else ''}
{pep['title']} was cracked by {ch_names.title().replace(' & ', ' & ')}. {n_walk} walked in on night one.
{ep['title']} needs a crew. Bring a partner, put your names on the list.

https://{S['host']}

— INSTAGRAM —

{ep['code']} · {ep['title']}. {when}, {clock} at {S['venue']}. {n_walk} walked in for {pep['title']} — who's in for {ep['code']}? Bring a partner.

#urbanplayground #padel #oman #muscat #muscatheist
""")
    print(f"built {OUT}  {len(page)/1024:.0f}KB  {DUR}s · {ep['code']} {ep['title']} · {when}")
    print(f"  champions {ch_names} · crew: {', '.join(c['name'] + ' (' + c['tag'] + ')' for c in crew)}")
    print(f"  caption {os.path.relpath(caps, HERE)}")


if __name__ == "__main__":
    main()
