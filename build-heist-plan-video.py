# -*- coding: utf-8 -*-
"""Muscat Heist — THE BRIEFING, a blueprint-style live story for a night in play.
1080x1920, 18s, 124 bpm.

The owner, 14 Dec 2026 ("change up the video, it's the same as last time"):
the recon film is a camera feed; this one is the plan on the table. A blue
drafting sheet, a padel court that draws itself in white lines, the crews as
a pinned dossier, the champions circled in red marker, the plan as a checklist.

   0.0  briefing   the court draws itself · MISSION BRIEFING · THE PLAN
   3.0  the crew   every pair tonight as a pinned card, group by group
   7.4  targets    the past champions playing tonight, circled one a beat
  11.4  the plan   win the group · survive the knockout · take the crown
  14.8  the ask    LIVE NOW · WHO PULLS IT OFF? · the link

Every name from the live state; refuses unless the night is today, drawn and
not completed.
  STATE=<state.json> PORTRAITS=<dir> python3.13 build-heist-plan-video.py
  CUT=$SP/heist-plan.cut.json python3.13 build-heist-audio.py
  PAGE=heist-plan.html NAME=heist-plan WAV=heist-plan.wav node record-heist-video.mjs
"""
import base64, datetime, html, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "heist-plan.html")
CUT = os.path.join(SP, "heist-plan.cut.json")
W, H = 1080, 1920
DUR, BPM = 18.0, 124.0
SPB = 60.0 / BPM
SCENES = [0.0, 3.0, 7.4, 11.4, 14.8]
BEATS = [round(k * SPB, 3) for k in range(int(DUR / SPB) + 1) if k * SPB < DUR]
LOCKS = [7.4 + 0.25, 7.4 + 0.25 + 2.5 * SPB, 7.4 + 0.25 + 5 * SPB]
STEPS = [11.4 + 0.5, 11.4 + 0.5 + 2 * SPB, 11.4 + 0.5 + 4 * SPB]


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def face(path, box=(260, 330)):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail(box)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=80)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def first(name):
    w = (name or "?").split()
    return w[0] if len(w) == 1 or len(w[0]) > 3 else " ".join(w[:2])


def main():
    S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
    st = json.load(open(os.environ.get("STATE") or os.path.join(SP, "he-now.json")))
    st = st.get("state", st)
    pdir = os.environ.get("PORTRAITS") or os.path.join(SP, "ep04p")
    today = datetime.date.today().isoformat()
    date = os.environ.get("NIGHT") or today
    if date not in S["nights"]:
        raise SystemExit(f"{date} is not a Heist night")
    k = S["nights"].index(date)
    sess = next((s for s in st["sessions"] if s["date"] == date), None)
    if not sess or not sess.get("teams"):
        raise SystemExit("tonight has no teams yet")
    if sess.get("completed") and not os.environ.get("ANYDAY"):
        raise SystemExit("tonight is completed — this film says LIVE NOW")
    ep = S["episodes"][k]
    by = {p["id"]: p for p in st["players"]}
    nm = lambda pid: (by.get(pid) or {}).get("name", "?")
    have = lambda pid: os.path.exists(os.path.join(pdir, pid + ".jpg"))
    noface = durl(os.path.join(HERE, "brand", "heist", "heist-noface.jpg"), "image/jpeg")
    pic = lambda pid, box=(260, 330): face(os.path.join(pdir, pid + ".jpg"), box) if have(pid) else noface
    teams = sorted(sess["teams"], key=lambda t: (t.get("group") or "", t["id"]))
    team_of = {pid: t for t in teams for pid in (t["p1Id"], t["p2Id"])}
    groups = sorted({t.get("group") for t in teams})

    # targets: one past champion per night, playing tonight, with a portrait
    hunted = []
    for j, d in enumerate(S["nights"][:k]):
        ps = next((s for s in st["sessions"] if s["date"] == d), None)
        fin = ((ps or {}).get("bracket") or {}).get("final") or {}
        if not fin.get("winner"):
            continue
        wt = next(t for t in ps["teams"] if t["id"] == (fin["team1Id"] if fin["winner"] == "team1" else fin["team2Id"]))
        for pid in (wt["p1Id"], wt["p2Id"]):
            t = team_of.get(pid)
            if t and have(pid):
                mate = t["p2Id"] if t["p1Id"] == pid else t["p1Id"]
                hunted.append([pic(pid, (420, 520)), first(nm(pid)).upper(), S["episodes"][j]["code"],
                               "now with " + first(nm(mate)), "Group " + (t.get("group") or "?")])
                break
    hunted = hunted[:3]
    if len(hunted) < 3:
        raise SystemExit(f"only {len(hunted)} past champions with portraits tonight")

    esc = html.escape
    cards = []
    for gi, g in enumerate(groups):
        col = [t for t in teams if t.get("group") == g]
        for ri, t in enumerate(col):
            cards.append(
                f'<div class="card" data-k="{len(cards)}" style="grid-column:{gi + 1};grid-row:{ri + 1}">'
                f'<div class="pp"><i style="background-image:url({pic(t["p1Id"])})"></i>'
                f'<i style="background-image:url({pic(t["p2Id"])})"></i></div>'
                f'<div class="cn"><span class="cnn">{esc(first(nm(t["p1Id"])).upper())}</span>'
                f'<span class="cnn">{esc(first(nm(t["p2Id"])).upper())}</span></div></div>')
    heads = "".join(f'<div class="gh" style="grid-column:{i + 1}">GROUP {esc(g)}</div>' for i, g in enumerate(groups))
    ncols = len(groups)
    pol = "".join(
        f'<div class="pol" id="pol{i}"><div class="pph" style="background-image:url({h[0]})"></div>'
        f'<svg class="ring" viewBox="0 0 100 100" preserveAspectRatio="none"><path id="ring{i}" d="M50 8 C82 6 95 30 93 52 C91 80 70 94 48 93 C22 92 6 74 7 50 C8 24 26 9 55 7" '
        f'fill="none" stroke="#FF2D4F" stroke-width="2.6" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/></svg>'
        f'<div class="pn"><span class="fitp">{esc(h[1])}</span></div>'
        f'<div class="pt">{esc(h[2])} CHAMPION</div><div class="pw">{esc(h[3])}</div></div>'
        for i, h in enumerate(hunted))
    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    nteams = len(teams)

    style = f"""
{bundle()}
:root{{--paper:#0E2C52;--paper2:#0A2140;--line:rgba(190,220,255,.13);--ink:#EAF4FF;--chalk:#CFE6FF;
  --red:#FF2D4F;--pink:#FF2D78;--gold:#FFC24A;--dark:#06101F}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--paper);color:var(--ink);font-family:'Archivo',sans-serif}}
#sheet{{position:absolute;inset:-60px;z-index:0;
  background:radial-gradient(120% 80% at 50% 40%,var(--paper),var(--paper2)),var(--paper);}}
#grid{{position:absolute;inset:-60px;z-index:1;opacity:1;
  background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px),
  linear-gradient(rgba(190,220,255,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(190,220,255,.06) 1px,transparent 1px);
  background-size:120px 120px,120px 120px,24px 24px,24px 24px}}
#court{{position:absolute;z-index:2;left:140px;top:360px;width:800px;height:1200px;opacity:.9}}
#court path,#court rect,#court line{{fill:none;stroke:var(--chalk);stroke-width:3}}
#vig{{position:absolute;inset:0;z-index:5;pointer-events:none;background:radial-gradient(120% 90% at 50% 50%,transparent 60%,rgba(0,0,0,.55) 100%)}}
#grain{{position:absolute;inset:-40px;z-index:5;opacity:.08;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
#flash{{position:absolute;inset:0;z-index:4;background:#fff;opacity:0;pointer-events:none}}
.stamp{{position:absolute;z-index:6;font-family:'JetBrains Mono',monospace;font-size:22px;letter-spacing:.16em;color:var(--chalk);opacity:.85}}
#tl{{top:186px;left:72px}} #tr{{top:186px;right:72px}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:.95;color:var(--ink);text-shadow:0 0 30px #0A2140,0 0 12px #0A2140}}
#s1 .mono,#sc1 .mono{{text-shadow:0 0 14px #0A2140,0 0 6px #0A2140}}
.h em{{font-style:normal;color:var(--red)}}
.fitspan,.fitp{{display:inline-block;white-space:nowrap}}
.kick{{font-size:28px;color:var(--gold)}}
.logo{{display:block;margin:0 auto;height:auto}}
/* 1 */
#s1k{{top:560px}} #s1a{{top:640px;font-size:250px}} #s1b{{top:930px;font-size:30px;color:var(--chalk)}}
#s1logo{{top:1180px}} #s1logo img{{width:540px}}
/* 2 */
#s2k{{top:240px}} #s2b{{top:290px;font-size:120px}}
#s2grid{{top:470px;left:28px;right:28px;padding:0 12px;display:grid;grid-template-columns:repeat({ncols},1fr);grid-auto-rows:auto;gap:14px 14px}}
.gh{{grid-row:1;font-family:'JetBrains Mono',monospace;font-size:22px;letter-spacing:.2em;color:var(--gold);
  border-bottom:2px solid var(--gold);padding-bottom:6px;text-align:center}}
#s2cards{{grid-column:1/-1;padding:0 10px;margin:0 -10px;display:grid;grid-template-columns:repeat({ncols},1fr);gap:16px 14px}}
.card{{background:#F2EDE2;padding:8px 8px 10px;box-shadow:0 10px 24px rgba(0,0,0,.45);min-width:0}}
.card .pp{{display:flex;gap:4px;height:150px}}
.card .pp i{{flex:1;background-size:cover;background-position:center 0%}}
.card .cn{{display:flex;flex-direction:column;align-items:center;padding-top:6px;overflow:hidden}}
.card .cnn{{font-weight:800;font-stretch:90%;font-size:22px;line-height:1.12;color:#1A1A24;white-space:nowrap}}
/* 3 */
#s3k{{top:240px}} #s3b{{top:290px;font-size:130px}}
#s3row{{top:520px;left:24px;right:24px;padding:0 16px;display:grid;grid-template-columns:repeat(3,1fr);gap:22px}}
.pol{{position:relative;background:#F2EDE2;padding:12px 12px 18px;box-shadow:0 16px 36px rgba(0,0,0,.5);min-width:0}}
.pol .pph{{height:390px;background-size:cover;background-position:center 0%}}
.pol .ring{{position:absolute;left:0;top:2px;height:418px;width:100%}}
.pol .pn{{text-align:center;padding-top:12px;font-weight:800;font-stretch:100%;font-size:44px;color:#1A1A24;line-height:1}}
.pol .pt{{text-align:center;font-family:'JetBrains Mono',monospace;font-size:19px;letter-spacing:.12em;color:#C0182F;padding-top:10px}}
.pol .pw{{text-align:center;font-family:'JetBrains Mono',monospace;font-size:19px;color:#3A3A48;padding-top:4px;text-transform:uppercase;letter-spacing:.06em}}
#s3c{{top:1300px;font-size:30px;color:var(--chalk)}}
/* 4 */
#s4k{{top:420px}} #s4b{{top:480px;font-size:150px}}
#s4list{{top:760px}}
.step{{display:flex;align-items:center;gap:30px;padding:26px 0;border-top:2px dashed rgba(207,230,255,.35)}}
.step:last-child{{border-bottom:2px dashed rgba(207,230,255,.35)}}
.box{{flex:none;width:64px;height:64px;border:4px solid var(--chalk);position:relative}}
.box svg{{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible}}
.box path{{fill:none;stroke:var(--red);stroke-width:9;stroke-linecap:round;stroke-linejoin:round}}
.st{{font-weight:800;font-stretch:112%;font-size:56px;text-transform:uppercase;white-space:nowrap;color:var(--ink)}}
.st small{{display:block;font-family:'JetBrains Mono',monospace;font-weight:500;font-size:22px;letter-spacing:.16em;color:var(--gold);margin-bottom:6px}}
#s4c{{top:1460px;font-size:30px;color:var(--gold)}}
/* 5 */
#s5live{{top:330px}}
.live{{display:inline-flex;align-items:center;gap:16px;padding:14px 30px;border-radius:999px;background:var(--red);color:#fff;font-weight:800;font-stretch:112%;font-size:40px;letter-spacing:.06em}}
.dot{{width:22px;height:22px;border-radius:50%;background:#fff}}
#s5b{{top:470px;font-size:200px;line-height:1.06}}
#s5c{{top:920px;font-size:30px;color:var(--chalk)}}
#s5logo{{top:1030px}} #s5logo img{{width:520px}}
#s5f{{top:1500px;font-size:36px;color:var(--ink);letter-spacing:.12em}}
"""
    court = """<svg id="court" viewBox="0 0 100 200" preserveAspectRatio="none">
<rect pathLength="100" stroke-dasharray="100" x="2" y="2" width="96" height="196"/>
<line pathLength="100" stroke-dasharray="100" x1="2" y1="100" x2="98" y2="100"/>
<line pathLength="100" stroke-dasharray="100" x1="2" y1="31" x2="98" y2="31"/>
<line pathLength="100" stroke-dasharray="100" x1="2" y1="169" x2="98" y2="169"/>
<line pathLength="100" stroke-dasharray="100" x1="50" y1="31" x2="50" y2="169"/>
</svg>"""
    tick = '<svg viewBox="0 0 92 92"><path pathLength="100" stroke-dasharray="100" stroke-dashoffset="100" d="M16 50 L38 72 L80 18"/></svg>'
    body = f"""
<div id="sheet"></div><div id="grid"></div>{court}<div id="flash"></div>
<div class="scene" id="sc1">
  <div class="blk c mono kick" id="s1k">Mission briefing · {esc(ep['code'])} of {len(S['nights']):02d}</div>
  <div class="blk c h" id="s1a"><span class="fitspan">THE <em>PLAN</em></span></div>
  <div class="blk c mono" id="s1b">{esc(ep['code'])} · tonight · {esc(S['venue'])}</div>
  <div class="blk" id="s1logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
</div>
<div class="scene" id="sc2">
  <div class="blk c mono kick" id="s2k">The crew · {len(groups)} groups</div>
  <div class="blk c h" id="s2b"><span class="fitspan">{nteams} <em>CREWS</em></span></div>
  <div class="blk" id="s2grid">{heads}<div id="s2cards">{''.join(cards)}</div></div>
</div>
<div class="scene" id="sc3">
  <div class="blk c mono kick" id="s3k">Persons of interest</div>
  <div class="blk c h" id="s3b"><span class="fitspan">THE <em>TARGETS</em></span></div>
  <div class="blk" id="s3row">{pol}</div>
  <div class="blk c mono" id="s3c">Past champions · new partners</div>
</div>
<div class="scene" id="sc4">
  <div class="blk c mono kick" id="s4k">Three steps</div>
  <div class="blk c h" id="s4b"><span class="fitspan">THE <em>PLAN</em></span></div>
  <div class="blk" id="s4list">
    <div class="step"><div class="box">{tick}</div><div class="st"><small>Step 1</small>Win your group</div></div>
    <div class="step"><div class="box">{tick}</div><div class="st"><small>Step 2</small>Survive the knockout</div></div>
    <div class="step"><div class="box">{tick}</div><div class="st"><small>Step 3</small>Take the crown</div></div>
  </div>
  <div class="blk c mono" id="s4c">Tonight's champions · {S['voucher']} OMR each</div>
</div>
<div class="scene" id="sc5">
  <div class="blk c" id="s5live"><span class="live"><span class="dot"></span>LIVE NOW</span></div>
  <div class="blk c h" id="s5b"><span class="fitspan">WHO PULLS</span><br><span class="fitspan"><em>IT OFF?</em></span></div>
  <div class="blk c mono" id="s5c">{esc(ep['code'])} · {esc(ep['title'])} · every score live</div>
  <div class="blk" id="s5logo"><img class="logo" src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c mono" id="s5f">{esc(S['host'])}</div>
</div>
<div class="stamp" id="tl">CLASSIFIED · {esc(ep['code'])}</div><div class="stamp" id="tr">{esc(date)}</div>
<div id="vig"></div><div id="grain"></div>
"""
    js = """
<script>
const DUR = %(dur)s, SCENES = %(scenes)s, BEATS = %(beats)s, LOCKS = %(locks)s, STEPS = %(steps)s, SPB = %(spb)s;
window.__dur = DUR; window.__scenes = SCENES;
const E = id => document.getElementById(id);
const clamp = (x,a,b) => x < a ? a : x > b ? b : x;
const ease = u => 1 - Math.pow(1 - clamp(u,0,1), 3);
function enter(el, u, rise) { const e = ease(u); el.style.opacity = clamp(u * 1.6, 0, 1).toFixed(3);
  el.style.transform = 'translateY(' + ((1 - e) * (rise === undefined ? 30 : rise)).toFixed(2) + 'px)'; }
function stamp(el, u) { const e = ease(u); el.style.opacity = clamp(u * 3, 0, 1).toFixed(3);
  el.style.transform = u < 1 ? 'scale(' + (1 + 0.3 * (1 - e)).toFixed(4) + ')' : 'none'; }
const CUTS = [...SCENES, ...LOCKS];
function fitAll() {
  const sc = [...document.querySelectorAll('.scene')];
  sc.forEach(el => el.style.display = 'block');
  for (const s of document.querySelectorAll('.fitspan')) {
    const box = s.closest('.blk'), room = box.clientWidth; let px = parseFloat(getComputedStyle(box).fontSize);
    while (s.getBoundingClientRect().width > room && px > 10) { px -= 2; box.style.fontSize = px + 'px'; }
    if (px <= 10) throw new Error('fit: ' + box.id);
  }
  for (const s of document.querySelectorAll('.fitp')) {
    const box = s.parentElement, room = box.clientWidth; let px = 44;
    while (s.getBoundingClientRect().width > room && px > 14) { px -= 1; box.style.fontSize = px + 'px'; }
  }
  // every card name one size: the largest at which all of them fit
  const ns = [...document.querySelectorAll('.cnn')]; let px = 22;
  const over = () => ns.some(n => n.getBoundingClientRect().width > n.parentElement.clientWidth);
  while (over() && px > 12) { px -= 1; ns.forEach(n => n.style.fontSize = px + 'px'); }
  for (const s of document.querySelectorAll('.st')) { let p = 56;
    while (s.scrollWidth > s.clientWidth && p > 20) { p -= 2; s.style.fontSize = p + 'px'; } }
  sc.forEach(el => el.style.display = 'none');
}
function sceneAt(t) { let i = 0; for (let k = 0; k < SCENES.length; k++) if (t >= SCENES[k]) i = k; return i; }
const courtEls = [...document.querySelectorAll('#court > *')];
window.__seek = function (t) {
  t = clamp(t, 0, DUR);
  const i = sceneAt(t), S = t - SCENES[i];
  document.querySelectorAll('.scene').forEach((el, k) => el.style.display = k === i ? 'block' : 'none');
  const cutAge = Math.min(...CUTS.map(c => t >= c ? t - c : 99));
  E('flash').style.opacity = (cutAge < 0.06 ? 0.14 * (1 - cutAge / 0.06) : 0).toFixed(3);
  // the court draws itself in the open, then stays as a ghost under everything
  courtEls.forEach((el, k) => el.style.strokeDashoffset = (100 * (1 - ease((t - 0.1 - k * 0.25) / 0.9))).toFixed(2));
  E('court').style.opacity = (i === 0 ? 0.9 - 0.55 * ease((t - 1.0) / 0.5) : 0.18).toFixed(2);
  E('grid').style.transform = 'translate(' + (-(t * 6) %% 120).toFixed(1) + 'px,' + (-(t * 10) %% 120).toFixed(1) + 'px)';
  E('grain').style.transform = 'translate(' + ((t * 137) %% 40 - 20).toFixed(1) + 'px,' + ((t * 91) %% 40 - 20).toFixed(1) + 'px)';
  if (i === 0) {
    enter(E('s1k'), (S - 0.6) / 0.4, 10);
    stamp(E('s1a'), (S - 1.0) / 0.25);
    enter(E('s1b'), (S - 1.5) / 0.4, 12);
    enter(E('s1logo'), (S - 1.9) / 0.5, 18);
  } else if (i === 1) {
    enter(E('s2k'), S / 0.4, 10); stamp(E('s2b'), (S - 0.05) / 0.25);
    document.querySelectorAll('.gh').forEach((el, k) => enter(el, (S - 0.3 - k * 0.08) / 0.3, 8));
    document.querySelectorAll('.card').forEach(el => {
      const k = +el.dataset.k, u = (S - 0.55 - k * 0.13) / 0.22;
      el.style.opacity = clamp(u * 2, 0, 1).toFixed(3);
      el.style.transform = 'rotate(' + (((k * 37) %% 7) - 3) * 0.6 + 'deg) translateY(' + ((1 - ease(u)) * -26).toFixed(1) + 'px)';
    });
  } else if (i === 2) {
    enter(E('s3k'), S / 0.4, 10); stamp(E('s3b'), (S - 0.05) / 0.25);
    LOCKS.forEach((L, k) => {
      const age = t - L, el = E('pol' + k);
      el.style.opacity = clamp(age / 0.1, 0, 1).toFixed(3);
      el.style.transform = 'rotate(' + [-3, 2, -2][k] + 'deg) translateY(' + ((1 - ease(age / 0.3)) * -40).toFixed(1) + 'px)';
      E('ring' + k).style.strokeDashoffset = (100 * (1 - ease((age - 0.3) / 0.5))).toFixed(2);
    });
    enter(E('s3c'), (t - LOCKS[2] - 0.8) / 0.4, 10);
  } else if (i === 3) {
    enter(E('s4k'), S / 0.4, 10); stamp(E('s4b'), (S - 0.05) / 0.25);
    document.querySelectorAll('.step').forEach((el, k) => {
      enter(el, (t - STEPS[k] + 0.35) / 0.3, 14);
      el.querySelector('path').style.strokeDashoffset = (100 * (1 - ease((t - STEPS[k]) / 0.35))).toFixed(2);
    });
    enter(E('s4c'), (t - STEPS[2] - 0.5) / 0.4, 10);
  } else {
    enter(E('s5live'), S / 0.4, 16);
    stamp(E('s5b'), (S - 0.25) / 0.25);
    enter(E('s5c'), (S - 0.9) / 0.4, 12);
    enter(E('s5logo'), (S - 1.2) / 0.5, 20);
    enter(E('s5f'), (S - 1.6) / 0.4, 12);
  }
};
document.querySelectorAll('.scene').forEach(el => el.style.display = 'block');
Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => { fitAll(); window.__seek(0); window.__ready = true; });
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "beats": json.dumps(BEATS), "locks": json.dumps(LOCKS),
       "steps": json.dumps(STEPS), "spb": SPB}
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — the briefing</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "bpm": BPM, "scenes": SCENES, "beats": BEATS, "hero": SCENES,
               "montage": sorted(LOCKS[1:] + STEPS + [round(3.0 + 0.55 + n * 0.13 * 4, 3) for n in range(1, 4)]),
               "wav": os.path.join(SP, "video", "heist-plan.wav")}, open(CUT, "w"))
    print(f"built {OUT}  {len(page)/1024:.0f}KB · {ep['code']} · {nteams} teams · targets "
          + ", ".join(h[1] for h in hunted))


if __name__ == "__main__":
    main()
