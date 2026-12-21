# -*- coding: utf-8 -*-
"""Muscat Heist — THE LINEUP, a live story for EP.06 THE DOUBLE CROSS. 1080x1920, 18s, 120 bpm.

The owner, 21 Dec 2026: a hype video for tonight, before the group results —
and "always change it up". Not the camera feed (recon), the blueprint
(briefing) or the vault (safe crack): a POLICE LINEUP. A bare strip light
flickers on over a height-chart wall; every crew steps into the lineup group by
group under a camera flash; old champion partnerships are TORN in half because
tonight they play on different teams; and an evidence board pins the
night's mark to every former partner who is against them tonight.

   0.0  the light    a strip light flickers on · EP.06 · THE DOUBLE CROSS
   3.0  the lineup   each group steps up against the height chart, one flash each
   7.4  the tear     champion partners from earlier nights, torn apart tonight
  11.6  the board    the player with the most old partners against them, strings to each
  15.0  the close    TRUST NO ONE · LIVE NOW

Every name is read from the live state: teams and groups from tonight's
session, partnerships and champions from the nights before it.

  STATE=<state.json> PORTRAITS=<dir> python3.13 build-heist-lineup-video.py
  CUT=$SP/heist-lineup.cut.json python3.13 build-heist-audio.py
  PAGE=heist-lineup.html NAME=heist-lineup WAV=heist-lineup.wav node record-heist-video.mjs
"""
import base64, datetime, html, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "heist-lineup.html")
CUT = os.path.join(SP, "heist-lineup.cut.json")
W, H = 1080, 1920
DUR, BPM = 18.0, 120.0
SPB = 60.0 / BPM
SCENES = [0.0, 3.0, 7.4, 11.6, 15.0]
BEATS = [round(k * SPB, 3) for k in range(int(DUR / SPB) + 1) if k * SPB < DUR]
FLICK = [0.35, 0.7, 1.1]
GROUPS_AT = [3.0 + 0.3 + k * 1.05 for k in range(4)]
TEARS = [7.4 + 0.5 + k * 1.35 for k in range(3)]
PINS = [11.6 + 0.9 + k * 0.5 for k in range(4)]


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def face(path, box=(300, 375)):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im = im.crop((0, 0, im.width, int(im.height * .8)))       # the painted name banner off
    im.thumbnail(box)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=80)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


COMMON = {"mohammed", "mohammad", "muhammad", "ahmed", "ali", "khalid", "salim", "said", "hamed"}


def first(name):
    w = (name or "?").split()
    if len(w) > 1 and w[0].lower() in COMMON:
        return w[-1]
    return w[0] if len(w) == 1 or len(w[0]) > 3 else " ".join(w[:2])


def main():
    S = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
    st = json.load(open(os.environ.get("STATE") or os.path.join(SP, "he-now.json")))
    st = st.get("state", st)
    pdir = os.environ.get("PORTRAITS") or os.path.join(SP, "ep06p")
    date = os.environ.get("NIGHT") or datetime.date.today().isoformat()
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
    pic = lambda pid, box=(300, 375): face(os.path.join(pdir, pid + ".jpg"), box) if have(pid) else noface
    teams = sorted(sess["teams"], key=lambda t: (t.get("group") or "", t["id"]))
    team_of = {pid: t for t in teams for pid in (t["p1Id"], t["p2Id"])}
    groups = sorted({t.get("group") for t in teams})[:4]

    # every earlier partnership between two players who are on DIFFERENT teams tonight
    split, champs = {}, []
    for j, d in enumerate(S["nights"][:k]):
        ps = next((s for s in st["sessions"] if s["date"] == d), None)
        if not ps:
            continue
        fin = (ps.get("bracket") or {}).get("final") or {}
        cid = (fin.get("team1Id") if fin.get("winner") == "team1" else fin.get("team2Id")) if fin.get("winner") else None
        for t in ps.get("teams", []):
            a, b = t["p1Id"], t["p2Id"]
            if a in team_of and b in team_of and team_of[a]["id"] != team_of[b]["id"]:
                split.setdefault(a, []).append((b, S["episodes"][j]["code"]))
                split.setdefault(b, []).append((a, S["episodes"][j]["code"]))
                if t["id"] == cid and have(a) and have(b):
                    champs.append((a, b, S["episodes"][j]["code"]))
    champs = champs[:3]
    if len(champs) < 3:
        raise SystemExit(f"only {len(champs)} split champion pairs tonight")
    mark = max((p for p in split if have(p)), key=lambda p: (len({x for x, _ in split[p]}), sum(team_of[x].get("group") == team_of[p].get("group") for x, _ in split[p])))
    exes = []
    for x, code in split[mark]:
        if x not in [e[0] for e in exes] and have(x):
            exes.append((x, code))
    exes = exes[:4]
    if len(exes) < 3:
        raise SystemExit("not enough old partners for the board")
    same = sum(team_of[x].get("group") == team_of[mark].get("group") for x, _ in exes)
    words = {2: "TWO", 3: "THREE", 4: "FOUR"}

    esc = html.escape
    lineup = ""
    for gi, g in enumerate(groups):
        rows = "".join(
            f'<div class="lr" data-g="{gi}" data-r="{ri}"><i class="ph" style="background-image:url({pic(t["p1Id"])})"></i>'
            f'<i class="ph" style="background-image:url({pic(t["p2Id"])})"></i>'
            f'<div class="ln"><b class="plq">{esc(g)}{ri + 1}</b><span class="lnn">{esc(first(nm(t["p1Id"])).upper())}</span>'
            f'<span class="lnn">{esc(first(nm(t["p2Id"])).upper())}</span></div></div>'
            for ri, t in enumerate([t for t in teams if t.get("group") == g]))
        lineup += f'<div class="grp" id="grp{gi}"><div class="gtag mono">GROUP {esc(g)} · STEP FORWARD</div>{rows}</div>'
    tears = ""
    for i, (a, b, code) in enumerate(champs):
        ga, gb = team_of[a].get("group"), team_of[b].get("group")
        tears += (f'<div class="tear" id="tear{i}"><div class="tk mono">{esc(code)} CHAMPIONS</div>'
                  f'<div class="pol"><div class="half l" id="hl{i}"><i style="background-image:url({pic(a, (420, 525))})"></i>'
                  f'<div class="hn"><span class="fitb">{esc(first(nm(a)).upper())}</span></div><div class="hg mono">GROUP {esc(ga)}</div></div>'
                  f'<div class="half r" id="hr{i}"><i style="background-image:url({pic(b, (420, 525))})"></i>'
                  f'<div class="hn"><span class="fitb">{esc(first(nm(b)).upper())}</span></div><div class="hg mono">GROUP {esc(gb)}</div></div></div></div>')
    spots = [(30, 420), (720, 420), (30, 1260), (720, 1260)]
    board = ""
    for i, (x, code) in enumerate(exes):
        sx, sy = spots[i]
        sg = team_of[x].get("group") == team_of[mark].get("group")
        board += (f'<div class="pin" id="pin{i}" style="left:{sx}px;top:{sy}px"><i style="background-image:url({pic(x, (300, 375))})"></i>'
                  f'<div class="pn"><span class="fitb">{esc(first(nm(x)).upper())}</span></div>'
                  f'<div class="pc mono">PARTNER {esc(code)}</div><div class="pg mono{" hot" if sg else ""}">{"HIS GROUP" if sg else "GROUP " + esc(team_of[x].get("group"))}</div></div>')
    strings = "".join(f'<line id="str{i}" x1="540" y1="1000" x2="{spots[i][0] + 165}" y2="{spots[i][1] + 150}"/>' for i in range(len(exes)))
    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")
    marks = "".join(f'<div class="hm" style="top:{y}px"><span>{170 + (1720 - y) // 9}</span></div>' for y in range(200, 1720, 90))

    style = f"""
{bundle()}
:root{{--wall:#1E2530;--wall2:#0E1218;--line:rgba(220,230,245,.22);--cream:#F6EAD3;--red:#FF2D4F;--pink:#FF2D78;--amber:#FFB547;--mist:#B9C3D2}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--wall2);color:var(--cream);font-family:'Archivo',sans-serif}}
#wall{{position:absolute;inset:0;z-index:0;background:linear-gradient(180deg,#2A3240,#161B23 70%,#0E1218)}}
#chart{{position:absolute;inset:0;z-index:1}}
.hm{{position:absolute;left:0;right:0;height:2px;background:var(--line)}}
.hm span{{position:absolute;right:20px;top:-30px;font-family:'JetBrains Mono',monospace;font-size:20px;color:rgba(220,230,245,.35)}}
#lamp{{position:absolute;left:-10%;right:-10%;top:-200px;height:1100px;z-index:2;pointer-events:none;
  background:radial-gradient(50% 60% at 50% 20%,rgba(255,244,214,.38),rgba(255,244,214,0) 70%)}}
#dark{{position:absolute;inset:0;z-index:8;background:#000;pointer-events:none}}
#flash{{position:absolute;inset:0;z-index:9;background:#fff;opacity:0;pointer-events:none}}
#grain{{position:absolute;inset:-40px;z-index:7;opacity:.08;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.h{{font-weight:800;font-stretch:112%;text-transform:uppercase;line-height:1;color:var(--cream);text-shadow:0 5px 0 rgba(0,0,0,.5)}}
.h em{{font-style:normal;color:var(--red)}}
.fitspan,.fitb{{display:inline-block;white-space:nowrap}}
.kick{{font-size:28px;color:var(--amber)}}
/* 1 */
#s1k{{top:420px}} #s1a{{top:560px;font-size:150px}} #s1t{{top:760px;font-size:150px;line-height:1.06}}
#stamp1{{top:1180px}}
.stampbox{{display:inline-block;border:8px solid var(--red);color:var(--red);padding:14px 34px;font-weight:800;font-stretch:112%;font-size:70px;letter-spacing:.04em;border-radius:10px;transform:rotate(-6deg)}}
#s1c{{top:1480px;font-size:28px;color:var(--mist)}}
/* 2 */
#s2k{{top:200px}} #s2b{{top:250px;font-size:120px}}
.grp{{position:absolute;left:60px;right:60px;top:420px;opacity:0}}
.gtag{{font-size:26px;color:var(--amber);margin-bottom:22px}}
.lr{{display:flex;align-items:center;gap:16px;height:300px;margin-bottom:22px;padding:12px;background:rgba(8,10,14,.55);border-left:8px solid var(--red);border-radius:6px}}
.lr .ph{{width:220px;height:276px;flex:none;background-size:cover;background-position:center 6%;border-radius:4px;filter:contrast(1.08)}}
.ln{{flex:1;min-width:0;display:flex;flex-direction:column;gap:10px;padding-left:10px}}
.plq{{align-self:flex-start;font-family:'JetBrains Mono',monospace;font-size:26px;background:var(--cream);color:#111;padding:6px 14px;border-radius:4px}}
.lnn{{font-weight:800;font-stretch:100%;font-size:44px;line-height:1.05;white-space:nowrap}}
/* 3 */
#s3k{{top:200px}} #s3b{{top:250px;font-size:120px}}
.tear{{position:absolute;left:60px;right:60px;top:440px;opacity:0}}
.tk{{text-align:center;font-size:30px;color:var(--amber);margin-bottom:24px}}
.pol{{position:relative;height:1000px}}
.half{{position:absolute;top:10px;width:440px;padding:22px 22px 30px;background:#EDE6D6;color:#151515;box-shadow:0 30px 60px rgba(0,0,0,.6)}}
.half.l{{left:24px;clip-path:polygon(0 0,100% 0,96% 8%,100% 17%,95% 27%,100% 38%,96% 49%,100% 60%,95% 71%,100% 82%,96% 91%,100% 100%,0 100%)}}
.half.r{{right:24px;clip-path:polygon(0 0,100% 0,100% 100%,0 100%,4% 91%,0 82%,5% 71%,0 60%,4% 49%,0 38%,5% 27%,0 17%,4% 8%)}}
.half i{{display:block;height:780px;background-size:cover;background-position:center 6%}}
.hn{{margin-top:20px;font-weight:800;font-stretch:100%;font-size:64px;line-height:1;overflow:hidden;text-align:center}}
.hg{{margin-top:14px;text-align:center;font-size:26px;color:var(--red);font-weight:700}}
/* 4 */
#s4k{{top:200px}} #s4b{{top:250px;font-size:120px}}
#cork{{position:absolute;inset:0;z-index:0}}
#cork line{{stroke:var(--red);stroke-width:6}}
#mark{{position:absolute;left:390px;top:790px;width:300px;z-index:2;text-align:center}}
#mark i{{display:block;height:375px;background-size:cover;background-position:center 6%;border:10px solid var(--cream);box-shadow:0 20px 40px rgba(0,0,0,.6)}}
#mark b{{display:block;margin-top:14px;font-weight:800;font-stretch:112%;font-size:50px}}
.pin{{position:absolute;z-index:2;width:330px;padding:14px;background:#EDE6D6;color:#151515;box-shadow:0 18px 36px rgba(0,0,0,.6);opacity:0}}
.pin i{{display:block;height:230px;background-size:cover;background-position:center 6%}}
.pn{{margin-top:10px;font-weight:800;font-stretch:100%;font-size:40px;line-height:1;overflow:hidden}}
.pc{{margin-top:8px;font-size:20px}}
.pg{{margin-top:6px;font-size:20px;font-weight:700;color:#555}}
.pg.hot{{color:var(--red)}}
#s4c{{top:1640px;font-size:28px;color:var(--cream)}}
/* 5 */
#s5live{{top:330px}}
.live{{display:inline-flex;align-items:center;gap:16px;padding:14px 30px;border-radius:999px;background:var(--pink);color:#0C0E12;font-weight:800;font-stretch:112%;font-size:40px;letter-spacing:.06em}}
.dot{{width:22px;height:22px;border-radius:50%;background:#0C0E12}}
#s5b{{top:480px;font-size:190px;line-height:1.04}}
#s5c{{top:960px;font-size:30px;color:var(--cream)}}
#s5logo{{top:1120px}} #s5logo img{{display:block;margin:0 auto;width:500px;height:auto}}
#s5f{{top:1620px;font-size:30px;color:var(--mist);letter-spacing:.12em}}
"""
    mfirst = first(nm(mark)).upper()
    body = f"""
<div id="wall"></div><div id="chart">{marks}</div><div id="lamp"></div>
<div class="scene" id="sc1">
  <div class="blk c mono kick" id="s1k">{esc(ep['code'])} of {len(S['nights']):02d} · {len(teams)} crews · {len(groups)} groups</div>
  <div class="blk c h" id="s1a"><span class="fitspan">{esc(ep['code'])}</span></div>
  <div class="blk c h" id="s1t"><span class="fitspan">THE DOUBLE</span><br><span class="fitspan"><em>CROSS</em></span></div>
  <div class="blk c" id="stamp1"><span class="stampbox">TRUST NO ONE</span></div>
  <div class="blk c mono" id="s1c">Tonight · {esc(S['venue'])}</div>
</div>
<div class="scene" id="sc2">
  <div class="blk c mono kick" id="s2k">The usual suspects</div>
  <div class="blk c h" id="s2b"><span class="fitspan">THE <em>LINEUP</em></span></div>
  {lineup}
</div>
<div class="scene" id="sc3">
  <div class="blk c mono kick" id="s3k">Champions together · split tonight</div>
  <div class="blk c h" id="s3b"><span class="fitspan">TORN <em>APART</em></span></div>
  {tears}
</div>
<div class="scene" id="sc4">
  <svg id="cork" viewBox="0 0 1080 1920">{strings}</svg>
  <div class="blk c mono kick" id="s4k">Every old partner · against him tonight</div>
  <div class="blk c h" id="s4b"><span class="fitspan">THE <em>MARK</em></span></div>
  <div id="mark"><i style="background-image:url({pic(mark, (360, 450))})"></i><b><span class="fitb">{esc(mfirst)}</span></b></div>
  {board}
  <div class="blk c mono" id="s4c">{words.get(len(exes), str(len(exes)))} old partners · {words.get(same, str(same)).lower() if same > 1 else ("one" if same == 1 else "none")} in his group</div>
</div>
<div class="scene" id="sc5">
  <div class="blk c" id="s5live"><span class="live"><span class="dot"></span>LIVE NOW</span></div>
  <div class="blk c h" id="s5b"><span class="fitspan">TRUST</span><br><span class="fitspan"><em>NO ONE</em></span></div>
  <div class="blk c mono" id="s5c">{esc(ep['code'])} · every score live</div>
  <div class="blk" id="s5logo"><img src="{logo}" alt="Urban Playground Muscat Heist"></div>
  <div class="blk c mono" id="s5f">{esc(S['host'])}</div>
</div>
<div id="grain"></div><div id="dark"></div><div id="flash"></div>
"""
    js = """
<script>
const DUR = %(dur)s, SCENES = %(scenes)s, FLICK = %(flick)s, GAT = %(gat)s, TEARS = %(tears)s, PINS = %(pins)s;
window.__dur = DUR; window.__scenes = SCENES;
const E = id => document.getElementById(id);
const clamp = (x,a,b) => x < a ? a : x > b ? b : x;
const ease = u => 1 - Math.pow(1 - clamp(u,0,1), 3);
function enter(el, u, rise) { const e = ease(u); el.style.opacity = clamp(u * 1.6, 0, 1).toFixed(3);
  el.style.transform = 'translateY(' + ((1 - e) * (rise === undefined ? 30 : rise)).toFixed(2) + 'px)'; }
function stamp(el, u) { el.style.opacity = clamp(u * 3, 0, 1).toFixed(3);
  el.style.transform = u < 1 ? 'scale(' + (1 + 0.3 * (1 - ease(u))).toFixed(4) + ')' : 'none'; }
function fitAll() {
  const sc = [...document.querySelectorAll('.scene')];
  sc.forEach(el => el.style.display = 'block');
  for (const s of document.querySelectorAll('.fitspan')) {
    const box = s.closest('.blk'), room = box.clientWidth; let px = parseFloat(getComputedStyle(box).fontSize);
    while (s.getBoundingClientRect().width > room && px > 10) { px -= 2; box.style.fontSize = px + 'px'; }
    if (px <= 10) throw new Error('fit: ' + box.id);
  }
  for (const s of document.querySelectorAll('.fitb')) {
    const box = s.parentElement, room = box.clientWidth; let px = parseFloat(getComputedStyle(box).fontSize);
    while (s.getBoundingClientRect().width > room && px > 14) { px -= 1; box.style.fontSize = px + 'px'; }
  }
  for (const n of document.querySelectorAll('.lnn')) { let px = 44;
    while (n.scrollWidth > n.parentElement.clientWidth && px > 16) { px -= 1; n.style.fontSize = px + 'px'; } }
  sc.forEach(el => el.style.display = 'none');
}
function sceneAt(t) { let i = 0; for (let k = 0; k < SCENES.length; k++) if (t >= SCENES[k]) i = k; return i; }
window.__seek = function (t) {
  t = clamp(t, 0, DUR);
  const i = sceneAt(t), S = t - SCENES[i];
  document.querySelectorAll('.scene').forEach((el, k) => el.style.display = k === i ? 'block' : 'none');
  // the strip light: dark, two flickers, on — and it dies again at the very end
  let dark = 0;
  if (t < FLICK[2]) dark = (t < FLICK[0] || (t > FLICK[0] + 0.08 && t < FLICK[1]) || (t > FLICK[1] + 0.06 && t < FLICK[2] - 0.12)) ? 0.92 : 0.15;
  dark = Math.max(dark, clamp((t - (DUR - 0.5)) / 0.5, 0, 1));
  E('dark').style.opacity = dark.toFixed(3);
  E('lamp').style.opacity = (0.85 + 0.15 * Math.sin(t * 31) * Math.sin(t * 7)).toFixed(3);
  const flashes = [...GAT, ...TEARS, ...SCENES.slice(1)];
  const age = Math.min(...flashes.map(c => t >= c ? t - c : 99));
  E('flash').style.opacity = (age < 0.12 ? 0.55 * (1 - age / 0.12) : 0).toFixed(3);
  E('grain').style.transform = 'translate(' + ((t * 137) %% 40 - 20).toFixed(1) + 'px,' + ((t * 91) %% 40 - 20).toFixed(1) + 'px)';
  if (i === 0) {
    enter(E('s1k'), (S - 1.1) / 0.4, 10);
    stamp(E('s1a'), (S - 1.25) / 0.22);
    stamp(E('s1t'), (S - 1.55) / 0.22);
    const sb = E('stamp1'); const u = (S - 2.05) / 0.18; sb.style.opacity = clamp(u * 4, 0, 1).toFixed(3);
    sb.style.transform = u < 1 ? 'scale(' + (1.6 - 0.6 * ease(u)).toFixed(3) + ')' : 'none';
    enter(E('s1c'), (S - 2.3) / 0.4, 10);
  } else if (i === 1) {
    enter(E('s2k'), S / 0.4, 10); stamp(E('s2b'), (S - 0.05) / 0.22);
    GAT.forEach((g, k) => {
      const el = E('grp' + k), on = t >= g && (k === GAT.length - 1 || t < GAT[k + 1]);
      el.style.opacity = on ? '1' : '0';
      el.querySelectorAll('.lr').forEach(r => {
        const u = (t - g - 0.05 * (+r.dataset.r)) / 0.25;
        r.style.opacity = clamp(u * 2, 0, 1).toFixed(3);
        r.style.clipPath = 'inset(0 ' + (100 * (1 - ease(u))).toFixed(1) + '%% 0 0)';
      });
    });
  } else if (i === 2) {
    enter(E('s3k'), S / 0.4, 10); stamp(E('s3b'), (S - 0.05) / 0.22);
    TEARS.forEach((g, k) => {
      const el = E('tear' + k), on = t >= g - 0.15 && (k === TEARS.length - 1 || t < TEARS[k + 1] - 0.15);
      el.style.opacity = on ? '1' : '0';
      const u = ease((t - g - 0.35) / 0.4);
      E('hl' + k).style.transform = 'translateX(' + (-4 * u).toFixed(1) + 'px) rotate(' + (-1.5 * u).toFixed(2) + 'deg)';
      E('hr' + k).style.transform = 'translateX(' + (4 * u).toFixed(1) + 'px) rotate(' + (1.5 * u).toFixed(2) + 'deg)';
    });
  } else if (i === 3) {
    enter(E('s4k'), S / 0.4, 10); stamp(E('s4b'), (S - 0.05) / 0.22);
    enter(E('mark'), (S - 0.4) / 0.35, 20);
    PINS.forEach((p, k) => {
      const pin = E('pin' + k); if (!pin) return;
      const u = (t - p) / 0.25; pin.style.opacity = clamp(u * 2, 0, 1).toFixed(3);
      pin.style.transform = 'rotate(' + ((k %% 2 ? 2 : -2) * ease(u)).toFixed(2) + 'deg) scale(' + (1 + 0.15 * (1 - ease(u))).toFixed(3) + ')';
      const s = E('str' + k); const len = 700, d = ease((t - p + 0.15) / 0.3);
      s.setAttribute('stroke-dasharray', len); s.setAttribute('stroke-dashoffset', (len * (1 - d)).toFixed(1));
    });
    enter(E('s4c'), (t - PINS[PINS.length - 1] - 0.4) / 0.4, 10);
  } else {
    enter(E('s5live'), (S - 0.2) / 0.4, 16);
    stamp(E('s5b'), (S - 0.45) / 0.22);
    enter(E('s5c'), (S - 0.9) / 0.4, 12);
    enter(E('s5logo'), (S - 1.2) / 0.5, 20);
    enter(E('s5f'), (S - 1.6) / 0.4, 12);
  }
};
document.querySelectorAll('.scene').forEach(el => el.style.display = 'block');
Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => { fitAll(); window.__seek(0); window.__ready = true; });
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "flick": json.dumps(FLICK), "gat": json.dumps(GROUPS_AT[:len(groups)]),
       "tears": json.dumps(TEARS), "pins": json.dumps(PINS[:len(exes)])}
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Muscat Heist — the lineup</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "bpm": BPM, "scenes": SCENES, "beats": BEATS, "hero": SCENES,
               "montage": sorted(FLICK + GROUPS_AT[1:len(groups)] + TEARS + PINS[:len(exes)]),
               "wav": os.path.join(SP, "video", "heist-lineup.wav")}, open(CUT, "w"))
    print(f"built {OUT}  {len(page)/1024:.0f}KB · {ep['code']} · {len(teams)} teams · torn "
          + ", ".join(f"{first(nm(a))}+{first(nm(b))} {c}" for a, b, c in champs)
          + f" · mark {first(nm(mark))}: " + ", ".join(f"{first(nm(x))} {c}" for x, c in exes))


if __name__ == "__main__":
    main()
