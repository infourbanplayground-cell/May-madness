# -*- coding: utf-8 -*-
"""Muscat Heist — the LIVE NOW film for a night in play, 1080x1920, 18s.

The owner, 2 Dec 2026 ("create the first session hype video"), with night one
already under way: a story to post WHILE the night runs. Same engine as the
launch film (build-heist-video.py) — deterministic __seek(t), the cut table
the score reads, the same recorder — but every name in it is TONIGHT's:

   0.0  the open     the logo, EP.0N · <TITLE>, TONIGHT · time · venue
   3.5  the crew     N TEAMS — the real pairs, faces side by side, one a beat
   8.0  the draw     the groups as they were drawn (four or five)
  11.0  the take     the pool counting up; tonight's champions' vouchers
  14.5  the ask      LIVE NOW · follow every score · the link

Every figure comes from heist-season.json and the live state; the pool is
DERIVED. It REFUSES to build unless the night is today, has its teams and is
not completed — a LIVE NOW story about a finished night is a lie in 200px type.

  STATE=<state.json> PORTRAITS=<dir of <id>.jpg> python3 build-heist-live-video.py
  CUT=$SP/heist-live.cut.json python3.13 build-heist-audio.py
  PAGE=heist-live.html NAME=heist-live WAV=heist-live.wav node record-heist-video.mjs
"""
import base64
import datetime
import html
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "heist-live.html")
CUT = os.path.join(SP, "heist-live.cut.json")
ART = os.path.join(HERE, "brand", "heist", "art")

W, H = 1080, 1920
DUR = 18.0
BPM = 120.0
SPB = 60.0 / BPM
SCENES = [0.0, 3.5, 8.0, 11.0, 14.5]
HERO = [0.0, 3.5, 8.0, 11.0, 14.5]
BEATS = [round(k * SPB, 3) for k in range(int(DUR / SPB))]
MONTAGE = [round(3.5 + k * SPB, 3) for k in range(9)]   # one pair a beat
WORDS = ["ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT",
         "NINE", "TEN", "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN",
         "SEVENTEEN", "EIGHTEEN", "NINETEEN", "TWENTY"]


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def art(name):
    p = os.path.join(ART, name[:-4] + "-1200.webp")
    return durl(p, "image/webp") if os.path.exists(p) else durl(os.path.join(ART, name), "image/jpeg")


def face(path):
    """A portrait at the size it is drawn (two to a 936px row), as WebP."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail((560, 700))
    b = io.BytesIO()
    im.save(b, "WEBP", quality=82)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def first(name):
    w = (name or "?").split()
    return w[0] if len(w) == 1 or len(w[0]) > 3 else " ".join(w[:2])


def main():
    S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
    st = json.load(open(os.environ.get("STATE") or os.path.join(SP, "he-now.json")))
    st = st.get("state", st)
    pdir = os.environ.get("PORTRAITS") or os.path.join(SP, "ep01")
    today = datetime.date.today().isoformat()
    date = os.environ.get("NIGHT") or today
    k = S["nights"].index(date) if date in S["nights"] else -1
    if k < 0:
        raise SystemExit(f"{date} is not a Heist night")
    sess = next((s for s in st["sessions"] if s["date"] == date), None)
    if not sess or not sess.get("teams"):
        raise SystemExit("tonight has no teams yet — nothing to show as LIVE NOW")
    if sess.get("completed") and not os.environ.get("ANYDAY"):
        raise SystemExit("tonight is completed — make the recap, not a LIVE NOW story")
    if date != today and not os.environ.get("ANYDAY"):
        raise SystemExit(f"{date} is not today ({today}) — this film says TONIGHT")

    ep = S["episodes"][k]
    pool = sum(S["seasonPrizes"]) + S["voucher"] * 2 * len(S["nights"])
    assert pool == 412, f"pool derived as {pool}; the posts assert 412"
    dbl = date in S["doubleNights"]
    hh, mm = map(int, S["time"].split(":"))
    clock = datetime.time(hh, mm).strftime("%-I:%M %p")
    by = {p["id"]: p for p in st["players"]}
    teams = sorted(sess["teams"], key=lambda t: (t.get("group") or "", t["id"]))
    nteams = len(teams)
    nword = WORDS[nteams] if nteams < len(WORDS) else str(nteams)

    # the montage: pairs where BOTH have a portrait, one group after another so
    # the cut walks the draw rather than repeating a group
    have = lambda pid: os.path.exists(os.path.join(pdir, pid + ".jpg"))
    full = [t for t in teams if have(t["p1Id"]) and have(t["p2Id"])]
    groups = sorted({t.get("group") for t in full})
    rr, gi = [], 0
    pools = {g: [t for t in full if t.get("group") == g] for g in groups}
    while len(rr) < len(MONTAGE) and any(pools.values()):
        g = groups[gi % len(groups)]
        if pools[g]:
            rr.append(pools[g].pop(0))
        gi += 1
    if len(rr) < len(MONTAGE):
        raise SystemExit(f"only {len(rr)} pairs with two portraits; the montage needs {len(MONTAGE)}")
    nm = lambda pid: (by.get(pid) or {}).get("name", "?")
    mont = [[face(os.path.join(pdir, t["p1Id"] + ".jpg")), face(os.path.join(pdir, t["p2Id"] + ".jpg")),
             f"{first(nm(t['p1Id']))} & {first(nm(t['p2Id']))}".upper(), "GROUP " + (t.get("group") or "?")]
            for t in rr]

    # the draw, as stored: four blocks of first names
    draw = {}
    for t in teams:
        draw.setdefault(t.get("group") or "?", []).append(f"{first(nm(t['p1Id']))} & {first(nm(t['p2Id']))}")
    esc = html.escape
    draw_html = "".join(
        f'<div class="grp"><div class="gl">GROUP {esc(g)}</div>'
        + "".join(f'<div class="gt"><span class="fitrow">{esc(x)}</span></div>' for x in draw[g]) + "</div>"
        for g in sorted(draw))

    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    eps = S["episodes"]
    plates = [("p0", art(ep["art"]), ep.get("artPos", "center"), 0),
              ("p2", art(eps[3]["art"]), eps[3].get("artPos", "center"), 2),
              ("p3", art(eps[6]["art"]), eps[6].get("artPos", "center"), 3),
              ("p4", art(eps[7]["art"]), eps[7].get("artPos", "center"), 4)]
    stage = "".join(
        f'<div class="plate" id="{i}" data-scene="{s}" style="background-image:url({u});'
        f'background-position:{pos}"></div>' for i, u, pos, s in plates)
    prizes = " / ".join(str(x) for x in S["seasonPrizes"])
    venue = S["venue"]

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
  background:linear-gradient(180deg,rgba(7,4,13,.80) 0,rgba(7,4,13,.52) 24%,rgba(7,4,13,.42) 46%,
  rgba(7,4,13,.86) 70%,rgba(7,4,13,.94) 100%)}}
#wash{{position:absolute;inset:0;z-index:1;pointer-events:none;opacity:0;
  background:radial-gradient(120% 70% at 50% 40%,rgba(255,45,120,.0),rgba(255,45,120,.30))}}
#flash{{position:absolute;inset:0;z-index:1;background:#FFF6E6;opacity:0;pointer-events:none}}
.bar{{position:absolute;left:0;right:0;height:0;background:var(--ink);z-index:6}}
#bt{{top:0}} #bb{{bottom:0}}
#grain{{position:absolute;inset:-40px;z-index:5;opacity:.10;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:.92;color:var(--sand);
  text-shadow:0 2px 0 rgba(7,4,13,.35),0 0 40px rgba(7,4,13,.45)}}
.h em{{font-style:normal;color:var(--pink)}}
.fitspan{{display:inline-block;white-space:nowrap}}
.kick{{font-size:26px;color:var(--peach);text-shadow:0 1px 3px rgba(7,4,13,.9)}}
.cred{{font-size:28px;color:var(--mist);line-height:1.7}}
.cred b{{color:var(--sand);font-weight:700}}
.logo{{display:block;margin:0 auto;height:auto}}
.live{{display:inline-flex;align-items:center;gap:16px;padding:14px 30px;border-radius:999px;
  background:var(--pink);color:var(--ink);font-weight:800;font-stretch:112%;font-size:40px;letter-spacing:.06em}}
.dot{{width:22px;height:22px;border-radius:50%;background:var(--ink)}}
/* 1 · the open */
#s1k{{top:250px;font-size:28px}}
#s1logo{{top:420px}} #s1logo img{{width:800px}}
#s1t{{top:1010px;font-size:120px}}
#s1c{{top:1230px;font-size:30px}}
#s1live{{top:1400px}}
/* 2 · the crew */
#s2k{{top:220px}}
#s2b{{top:280px;font-size:170px}}
#s2pair{{top:560px;height:700px;display:flex;gap:24px}}
.pf{{flex:1;min-width:0;height:100%;background-size:cover;background-position:center 0%;
  border:4px solid var(--sand);border-radius:28px;box-shadow:0 30px 60px rgba(7,4,13,.55)}}
#s2n{{top:1310px;font-size:80px}}
#s2g{{top:1420px;font-size:30px;color:var(--peach)}}
#s2c{{top:1600px;font-size:26px;color:var(--sand)}}
/* 3 · the draw */
#s3k{{top:400px}}
#s3b{{top:460px;font-size:170px}}
#s3grid{{top:730px;display:grid;grid-template-columns:1fr 1fr;gap:56px 40px}}
.grp{{min-width:0;border-top:3px solid var(--pink);padding-top:20px}}
.gl{{font-family:'JetBrains Mono',monospace;font-size:26px;letter-spacing:.2em;color:var(--peach);margin-bottom:14px}}
.gt{{font-weight:800;font-stretch:100%;font-size:40px;line-height:1.35;text-transform:uppercase;white-space:nowrap;overflow:hidden}}
.fitrow{{display:inline-block;white-space:nowrap}}
/* five groups (20 teams, 7 Dec 2026): tighter rows, the odd group centred under the rest */
#s3grid[data-groups="5"]{{top:690px;gap:36px 40px}}
#s3grid[data-groups="5"] .gt{{font-size:36px}}
#s3grid[data-groups="5"] .grp:nth-child(5){{grid-column:1/-1;justify-self:center;width:calc(50% - 20px)}}
/* 4 · the take */
#s4k{{top:350px}}
#s4n{{top:490px;font-size:400px;line-height:.86;letter-spacing:-.03em;color:var(--sand)}}
#s4u{{top:910px;font-size:40px;color:var(--peach)}}
#s4rows{{top:1110px}}
.mr{{display:flex;justify-content:space-between;align-items:baseline;gap:24px;padding:24px 0;border-top:2px solid var(--line)}}
.mr:last-child{{border-bottom:2px solid var(--line)}}
.mr .k{{font-size:24px;color:var(--mist);white-space:nowrap}}
.mr .v{{font-weight:800;font-stretch:112%;font-size:58px;white-space:nowrap;color:var(--sand)}}
.mr .v small{{font-size:28px;color:var(--peach);margin-left:8px}}
/* 5 · the ask */
#s5logo{{top:250px}} #s5logo img{{width:520px}}
#s5live{{top:700px}}
#s5b{{top:820px;font-size:200px}}
#s5c{{top:1060px;font-size:30px;color:var(--peach)}}
#s5d{{top:1260px;font-size:84px}}
#s5f{{top:1560px;font-size:34px;color:var(--sand);letter-spacing:.12em}}
"""

    body = f"""
<div id="stage">{stage}</div>
<div id="scrim"></div><div id="wash"></div><div id="flash"></div>

<div class="scene" id="sc1">
  <div class="blk c mono kick" id="s1k">{esc(ep['code'])} of {len(S['nights']):02d}{' · Double points' if dbl else ''}</div>
  <div class="blk" id="s1logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c h" id="s1t"><span class="fitspan">{esc(ep['title'].upper())}</span></div>
  <div class="blk c mono cred" id="s1c"><b>TONIGHT</b> · {clock} · {esc(venue)}</div>
  <div class="blk c" id="s1live"><span class="live"><span class="dot"></span>LIVE NOW</span></div>
</div>

<div class="scene" id="sc2">
  <div class="blk c mono kick" id="s2k">The crew is in</div>
  <div class="blk c h" id="s2b"><span class="fitspan">{nword} <em>TEAMS</em></span></div>
  <div class="blk" id="s2pair"><div class="pf" id="f1"></div><div class="pf" id="f2"></div></div>
  <div class="blk c h" id="s2n"><span class="fitspan" id="s2nn">{esc(mont[0][2])}</span></div>
  <div class="blk c mono" id="s2g">{esc(mont[0][3])}</div>
  <div class="blk c mono" id="s2c">{nteams * 2} players · {len(draw)} groups · one night</div>
</div>

<div class="scene" id="sc3">
  <div class="blk c mono kick" id="s3k">The draw</div>
  <div class="blk c h" id="s3b"><span class="fitspan">THE <em>GROUPS</em></span></div>
  <div class="blk" id="s3grid" data-groups="{len(draw)}">{draw_html}</div>
</div>

<div class="scene" id="sc4">
  <div class="blk c mono kick" id="s4k">The take</div>
  <div class="blk c h" id="s4n" data-n="{pool}">{pool}</div>
  <div class="blk c mono" id="s4u">OMR on the table</div>
  <div class="blk" id="s4rows">
    <div class="mr"><div class="mono k">Tonight's champions</div><div class="v">{S['voucher']}<small>OMR EACH</small></div></div>
    <div class="mr"><div class="mono k">Season top three</div><div class="v">{prizes}</div></div>
    <div class="mr"><div class="mono k">Reach the knockout</div><div class="v">A CARD</div></div>
  </div>
</div>

<div class="scene" id="sc5">
  <div class="blk" id="s5logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c" id="s5live"><span class="live"><span class="dot"></span>LIVE NOW</span></div>
  <div class="blk c h" id="s5b"><span class="fitspan">{esc(ep['code'])}</span></div>
  <div class="blk c mono" id="s5c">{esc(ep['title'])} · {esc(venue)}</div>
  <div class="blk c h" id="s5d"><span class="fitspan">EVERY SCORE, <em>LIVE.</em></span></div>
  <div class="blk c mono" id="s5f">{esc(S['host'])}</div>
</div>
<div class="bar" id="bt"></div><div class="bar" id="bb"></div><div id="grain"></div>
"""

    js = """
<script>
const DUR = %(dur)s, SCENES = %(scenes)s, BEATS = %(beats)s, HERO = %(hero)s, MONT = %(mont)s, PAIRS = %(pairs)s, POOL = %(pool)s;
window.__dur = DUR; window.__scenes = SCENES;
const E = id => document.getElementById(id);
const clamp = (x,a,b) => x < a ? a : x > b ? b : x;
const TRACK = 0.06;
const ease = u => 1 - Math.pow(1 - clamp(u,0,1), 3);
const inout = u => { u = clamp(u,0,1); return u < .5 ? 4*u*u*u : 1 - Math.pow(-2*u+2,3)/2; };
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
    if (u >= 0 && u <= 1) e = Math.max(e, Math.pow(1 - u, 3) * (HERO.includes(b) ? 1 : 0.4));
  }
  return clamp(e, 0, 1);
}
function fitAll() {
  const sc = [...document.querySelectorAll('.scene')];
  sc.forEach(el => el.style.display = 'block');
  for (const s of document.querySelectorAll('.fitspan')) {
    const box = s.closest('.blk'), room = box.clientWidth;
    let px = parseFloat(getComputedStyle(s.parentElement).fontSize);
    if (room <= 0) throw new Error('fit: ' + box.id + ' has no width');
    const tgt = s.parentElement;
    const texts = s.id === 's2nn' ? PAIRS.map(x => x[2]) : [s.textContent];
    const keep = s.textContent;
    if (s.id !== 's2nn') s.style.letterSpacing = TRACK + 'em';
    for (const tx of texts) { s.textContent = tx;
      while (s.getBoundingClientRect().width > room && px > 10) { px -= 2; tgt.style.fontSize = px + 'px'; } }
    s.textContent = keep; s.style.letterSpacing = '';
    if (px <= 10) throw new Error('fit: ' + box.id + ' hit the floor');
  }
  // the draw: every team line in ONE size, the largest at which all of them fit their cell
  const rows = [...document.querySelectorAll('.gt')];
  let px = 40;
  const over = () => rows.some(r => r.firstChild.getBoundingClientRect().width > r.clientWidth);
  while (over() && px > 12) { px -= 1; rows.forEach(r => r.style.fontSize = px + 'px'); }
  sc.forEach(el => el.style.display = 'none');
}
function sceneAt(t) { let i = 0; for (let k = 0; k < SCENES.length; k++) if (t >= SCENES[k]) i = k; return i; }
const plates = [...document.querySelectorAll('.plate')];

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
  // the crew scene stands on the night's own painting, darkened, behind the faces
  if (i === 1) { const p0 = E('p0'); p0.style.opacity = '0.55'; p0.style.transform = 'scale(' + (1.16 + 0.01 * e).toFixed(4) + ')'; }

  let m = -1;
  if (i === 1) for (let k = 0; k < MONT.length; k++) if (t >= MONT[k]) m = k;
  const cutAge = Math.min(...[...SCENES, ...MONT].map(c => t >= c ? t - c : 99));
  E('flash').style.opacity = (cutAge < 0.067 ? 0.32 * (1 - cutAge / 0.067) : 0).toFixed(3);
  const bar = (i === 0 ? 120 * (1 - ease(S / 1.2)) : 0) + 26 * e;
  E('bt').style.height = E('bb').style.height = bar.toFixed(1) + 'px';
  E('wash').style.opacity = (i === 4 ? 0.40 + 0.30 * e : 0).toFixed(3);
  E('grain').style.transform = 'translate(' + ((t * 137) %% 40 - 20).toFixed(1) + 'px,' + ((t * 91) %% 40 - 20).toFixed(1) + 'px)';
  const pulse = 1 + 0.05 * e;

  if (i === 0) {
    enter(E('s1k'), (S - 0.30) / 0.6, 14);
    const u = ease((S - 0.10) / 1.1);
    E('s1logo').style.opacity = clamp(((S - 0.10) / 1.1) * 1.4, 0, 1).toFixed(3);
    E('s1logo').style.transform = 'scale(' + (1.12 - 0.12 * u + 0.02 * e).toFixed(4) + ')';
    enter(E('s1t'), (S - 0.90) / 0.7, 36, true);
    enter(E('s1c'), (S - 1.40) / 0.6, 16);
    enter(E('s1live'), (S - 1.90) / 0.5, 20);
    E('s1live').firstChild.style.transform = 'scale(' + pulse.toFixed(4) + ')';
  } else if (i === 1) {
    enter(E('s2k'), S / 0.5, 14);
    enter(E('s2b'), (S - 0.05) / 0.6, 36, true);
    const x = PAIRS[Math.max(0, m)];
    E('f1').style.backgroundImage = 'url(' + x[0] + ')';
    E('f2').style.backgroundImage = 'url(' + x[1] + ')';
    E('s2nn').textContent = x[2];
    E('s2g').textContent = x[3];
    const mu = (t - MONT[Math.max(0, m)]) / 0.22;
    const pe = ease(mu);
    E('s2pair').style.opacity = clamp(mu * 2, 0, 1).toFixed(3);
    // motion lives in the BACKGROUND (a push-in), never a transform on the frame:
    // a transformed child overflows its block and reads as content cut off
    const bs = (118 - 18 * pe + 2 * e).toFixed(2) + '%%';
    E('f1').style.backgroundSize = E('f2').style.backgroundSize = 'auto ' + bs;
    E('f1').style.backgroundPosition = (50 - 6 * (1 - pe)).toFixed(1) + '%% 0%%';
    E('f2').style.backgroundPosition = (50 + 6 * (1 - pe)).toFixed(1) + '%% 0%%';
    E('s2n').style.opacity = E('s2g').style.opacity = clamp(mu * 1.8, 0, 1).toFixed(3);
    enter(E('s2c'), (S - 0.40) / 0.6, 14);
  } else if (i === 2) {
    enter(E('s3k'), S / 0.5, 14);
    enter(E('s3b'), (S - 0.05) / 0.7, 36, true);
    document.querySelectorAll('#s3grid .grp').forEach((el, k) => {
      const u = (S - 0.55 - k * 0.30) / 0.5;
      el.style.opacity = clamp(u * 1.7, 0, 1).toFixed(3);
      el.style.transform = 'translateY(' + ((1 - ease(u)) * 26).toFixed(2) + 'px)';
    });
  } else if (i === 3) {
    enter(E('s4k'), S / 0.5, 14);
    E('s4n').style.opacity = clamp(S / 0.3, 0, 1).toFixed(3);
    E('s4n').textContent = Math.round(POOL * inout((S - 0.05) / 1.4));
    E('s4n').style.transform = 'scale(' + (1 + 0.025 * e).toFixed(4) + ')';
    enter(E('s4u'), (S - 0.9) / 0.5, 14);
    document.querySelectorAll('#s4rows .mr').forEach((el, k) => {
      const u = (S - 1.30 - k * 0.30) / 0.45;
      el.style.opacity = clamp(u * 1.7, 0, 1).toFixed(3);
      el.style.transform = 'translateY(' + ((1 - ease(u)) * 22).toFixed(2) + 'px)';
    });
  } else {
    const lu = ease(S / 0.9);
    E('s5logo').style.opacity = clamp(S / 0.6, 0, 1).toFixed(3);
    E('s5logo').style.transform = 'scale(' + (1.08 - 0.08 * lu + 0.015 * e).toFixed(4) + ')';
    enter(E('s5live'), (S - 0.25) / 0.5, 20);
    E('s5live').firstChild.style.transform = 'scale(' + pulse.toFixed(4) + ')';
    enter(E('s5b'), (S - 0.45) / 0.7, 36, true);
    enter(E('s5c'), (S - 0.85) / 0.5, 14);
    enter(E('s5d'), (S - 1.30) / 0.6, 30, true);
    enter(E('s5f'), (S - 1.80) / 0.5, 14);
  }
};
document.querySelectorAll('.scene').forEach(el => el.style.display = 'block');
Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => { fitAll(); window.__seek(0); window.__ready = true; });
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "beats": json.dumps(BEATS),
       "hero": json.dumps(HERO), "mont": json.dumps(MONTAGE), "pairs": json.dumps(mont), "pool": pool}

    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — live now</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    os.makedirs(SP, exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "bpm": BPM, "scenes": SCENES, "beats": BEATS, "hero": HERO,
               "montage": MONTAGE, "wav": os.path.join(SP, "video", "heist-live.wav")}, open(CUT, "w"))

    caps = os.path.join(HERE, "brand", "heist", "nights", f"ep{k + 1:02d}", "LIVE-CAPTION.txt")
    os.makedirs(os.path.dirname(caps), exist_ok=True)
    open(caps, "w", encoding="utf-8").write(
        f"""{S['name']} — {ep['code']} LIVE NOW story
{'=' * 54}

— WHATSAPP / STORY —

🔴 LIVE NOW · {ep['code']} · {ep['title'].upper()}
{nteams} teams, {len(draw)} groups, one night{' — double points' if dbl else ''}.
Tonight's champions take {S['voucher']} OMR vouchers each. Reach the knockout and you're dealt a card.

Every score, live: https://{S['host']}

— INSTAGRAM —

{ep['code']} · {ep['title']}. {nteams} teams are in and {S['name']} is live at {venue}. Follow every score at {S['host']}.

#urbanplayground #padel #oman #muscat #muscatheist
""")
    print(f"built {OUT}  {len(page)/1024:.0f}KB  {DUR:.0f}s · {ep['code']} {ep['title']} · {nteams} teams")
    print(f"  montage: {', '.join(x[2] for x in mont)}")
    print(f"  caption {os.path.relpath(caps, HERE)}")


if __name__ == "__main__":
    main()
