"""TONIGHT'S DRAW — a 7.8s hype cut for National's final night (owner, 30 Nov
2026: "using today's draw, create a hype video 5-8 seconds").

Six scenes, because the Omani score (build-national-omani-audio.py) is built
on six and puts its stop and stamp on the fifth:

  0  FINAL ROUND · TONIGHT          the lockup, the word
  1  GROUP A + GROUP B              the draw, faces and full names
  2  GROUP C + GROUP D
  3  16 PAIRS. ONE CROWN.           counted from the draw, not typed
  4  2X                             only if tonight's night carries doublePoints
  5  TONIGHT · 5:30 PM · the link   the time read from the season's schedule line

Every name, group and count is read from the live state (NA_STATE, default
$SP/na-live.json): the night is the one dated today, Muscat time, and the
build REFUSES if there is none, if it has no draw, or if it is already played —
a draw film for a night that is over is worse than none. The faces are
NATIONAL's own photos (NA_PHOTOS / photoUrl), never the Heist portraits
(owner, 24 Nov). The page exposes window.__seek(t) and has no CSS animation,
so record-national-draw.mjs scrubs it frame by frame.

  ssh urbanpadel 'curl -s localhost:3011/state'  > $SP/na-live.json
  ssh urbanpadel 'curl -s localhost:3011/photos' > $SP/na-photos.json
  python3.13 build-national-draw-video.py        # AS_OF=2026-11-30 to pin the day
  CUT=$SP/national-draw.cut.json python3.13 build-national-omani-audio.py
  node record-national-draw.mjs                  # CONTACT=1 for a strip only
"""
import base64
import html
import io
import json
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
CFG = json.load(open(os.path.join(HERE, "national-season.json"), encoding="utf-8"))
P = CFG["palette"]
ST = json.load(open(os.environ.get("NA_STATE") or os.path.join(SP, "na-live.json")))
ST = ST.get("state", ST)
PH = json.load(open(os.environ.get("NA_PHOTOS") or os.path.join(SP, "na-photos.json")))
PH = PH.get("photos", PH)
PLAYERS = {p["id"]: p for p in ST["players"]}

today = (date.fromisoformat(os.environ["AS_OF"]) if os.environ.get("AS_OF")
         else datetime.now(timezone(timedelta(hours=4))).date())
night = next((s for s in ST["sessions"] if s.get("date") == today.isoformat()), None)
if not night:
    raise SystemExit(f"no National night dated {today} — nothing to hype")
if night.get("completed"):
    raise SystemExit(f"{today}'s night is already played — a draw film now would be stale")
teams = night.get("teams") or []
if not teams or any(not t.get("group") for t in teams):
    raise SystemExit("tonight has no complete draw yet (teams without a group)")
groups = sorted({t["group"] for t in teams})
if len(groups) != 4:
    raise SystemExit(f"the cut lays out four groups, tonight has {len(groups)}: {groups}")
is_final = today.isoformat() == CFG.get("finalsDate")
double = bool(night.get("doublePoints"))
m = re.search(r"(\d{1,2}:\d{2}\s*[AP]M)", CFG["schedule"], re.I)
if not m:
    raise SystemExit("the season's schedule line carries no start time")
TIME = m.group(1).upper()
NPAIRS = len(teams)
SD = json.load(open(os.environ.get("NA_STANDINGS") or os.path.join(SP, "na-standings.json")))
if SD.get("remaining") != [today.isoformat()]:
    raise SystemExit(f"standings say {SD.get('remaining')} remain — re-run ops/national-standings.mjs on today's state")
RACE = SD["table"][:3]
GROUP_OF = {pid: t["group"] for t in teams for pid in (t["p1Id"], t["p2Id"])}


def race_block():
    lead = RACE[0]["pts"]
    rows = []
    for i, r in enumerate(RACE):
        gap = "LEADS" if i == 0 else f"−{lead - r['pts']}"
        g = GROUP_OF.get(r["id"])
        rows.append(f'<div class="rr{" lead" if i == 0 else ""}" data-in="{i + 1}">{chip(r["id"])}'
                    f'<div class="rn"><span>{html.escape(r["name"].upper())}</span>'
                    f'<em>{"GROUP " + g if g else "NOT DRAWN TONIGHT"}</em></div>'
                    f'<div class="rp"><b>{r["pts"]}</b><i>{gap}</i></div></div>')
    return "".join(rows)
NPLAYERS = len({t["p1Id"] for t in teams} | {t["p2Id"] for t in teams})


def face(pid):
    src = PH.get(pid)
    raw = None
    if src and src.startswith("data:image"):
        raw = base64.b64decode(src.split(",", 1)[1])
    elif (PLAYERS.get(pid) or {}).get("photoUrl"):
        try:
            req = urllib.request.Request(PLAYERS[pid]["photoUrl"], headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=20).read()
        except Exception as e:
            print(f"  photo for {PLAYERS[pid]['name']} not fetched: {e}")
    if not raw:
        return None
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im.thumbnail((220, 220))
        b = io.BytesIO(); im.save(b, "JPEG", quality=84); raw = b.getvalue()
    except ImportError:
        pass
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode()


def chip(pid):
    p = PLAYERS.get(pid) or {"name": "?"}
    f = face(pid)
    if f:
        return f'<i class="fc" style="background-image:url({f})"></i>'
    return f'<i class="fc ini">{html.escape((p["name"] or "?")[0].upper())}</i>'


def group_block(g, k):
    rows = []
    for j, t in enumerate(x for x in teams if x["group"] == g):
        n1 = html.escape(PLAYERS.get(t["p1Id"], {}).get("name", "?").upper())
        n2 = html.escape(PLAYERS.get(t["p2Id"], {}).get("name", "?").upper())
        rows.append(f'<div class="row" data-in="{k * 4 + j}">{chip(t["p1Id"])}{chip(t["p2Id"])}'
                    f'<div class="nm"><span>{n1}</span><span>{n2}</span></div></div>')
    return (f'<div class="grp"><div class="gh" data-in="{k * 4 - 1 if k else -1}">'
            f'<b>{g}</b><span>GROUP {g}</span></div>{"".join(rows)}</div>')


def lockup():
    raw = open(os.path.join(HERE, "brand/national/national-stack.png"), "rb").read()
    return "data:image/png;base64," + base64.b64encode(raw).decode()


def band():
    raw = open(os.path.join(HERE, "brand/national/masar-band.png"), "rb").read()
    return "data:image/png;base64," + base64.b64encode(raw).decode()


SCENES = [0.00, 1.20, 2.50, 3.70, 5.20, 6.30]
DUR = 7.90
HERO = [0.00, 1.20, 2.50, 3.70, 5.20, 6.30]

PAGE = r"""<!doctype html><html><head><meta charset="utf-8">
<style>@@BUNDLE@@
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background:@@BG@@}
#stage{position:absolute;inset:0;overflow:hidden;background:radial-gradient(120% 80% at 50% 38%,@@FLAG@@ 0%,@@BG@@ 48%,@@DEEP@@ 100%)}
.trim{position:absolute;left:36px;right:36px;height:56px;border-radius:28px;background:url(@@BAND@@) repeat-x;background-size:auto 56px;z-index:9}
.trim.t{top:18px}.trim.b{bottom:18px}
.sc{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;padding:200px 70px 230px}
.d{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;line-height:.9;color:@@IVORY@@;text-transform:uppercase;white-space:nowrap}
.k{font-family:'JetBrains Mono',monospace;font-weight:700;letter-spacing:.3em;color:@@ROSE@@;font-size:34px;white-space:nowrap;margin-bottom:34px}
.d{padding:0 .06em}
#s0 img{width:440px;height:auto;margin-bottom:46px;filter:drop-shadow(0 10px 24px rgba(0,0,0,.35))}
#s0 .d1{font-size:196px}#s0 .d2{font-size:132px;color:@@INK@@;background:@@IVORY@@;padding:10px 36px 18px;margin-top:22px;border-radius:14px}
.grps{display:flex;flex-direction:column;gap:56px;width:100%}
.gh{display:flex;align-items:center;gap:22px;margin-bottom:16px}
.gh b{width:84px;height:84px;border-radius:18px;background:@@IVORY@@;color:@@BG@@;display:grid;place-items:center;font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;font-size:62px;line-height:1}
.gh span{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;font-size:64px;color:@@IVORY@@;line-height:1}
.row{display:flex;align-items:center;gap:14px;height:112px;padding:0 18px;margin-top:10px;border-radius:48px;background:rgba(26,10,12,.34);border:2px solid rgba(247,241,230,.18)}
.fc{flex:none;width:88px;height:88px;border-radius:50%;background:#520B12 center/cover;border:3px solid @@IVORY@@;display:grid;place-items:center;font:italic 900 34px 'Archivo',sans-serif;color:@@IVORY@@;font-style:normal}
.fc+.fc{margin-left:-26px}
.nm{display:flex;flex-direction:column;min-width:0;margin-left:10px}
.nm span{font-family:'Archivo',sans-serif;font-variation-settings:'wdth' 100,'wght' 800;font-size:40px;line-height:1.05;color:#fff;white-space:nowrap;overflow:hidden}
.nm span+span{color:@@ROSE@@}
#s3 .race{width:100%;display:flex;flex-direction:column;gap:22px;margin-bottom:40px}
.rr{display:flex;align-items:center;gap:26px;height:170px;padding:0 34px 0 22px;border-radius:85px;background:rgba(26,10,12,.34);border:2px solid rgba(247,241,230,.2)}
.rr.lead{background:@@IVORY@@;border-color:@@IVORY@@}
.rr .fc{width:126px;height:126px;font-size:52px}
.rn{flex:1;min-width:0;display:flex;flex-direction:column;gap:8px}
.rn span{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 110,'wght' 900;font-size:54px;line-height:1.05;color:@@IVORY@@;white-space:nowrap;overflow:hidden}
.rn em{font-family:'JetBrains Mono',monospace;font-style:normal;font-weight:700;font-size:26px;letter-spacing:.2em;color:@@ROSE@@}
.rp{display:flex;flex-direction:column;align-items:flex-end}
.rp b{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;font-size:84px;line-height:1;color:@@IVORY@@}
.rp i{font-family:'JetBrains Mono',monospace;font-style:normal;font-weight:700;font-size:28px;color:@@ROSE@@;margin-top:6px}
.rr.lead .rn span,.rr.lead .rp b{color:@@INK@@}.rr.lead .rn em,.rr.lead .rp i{color:@@BG@@}
#s3 .n{font-size:300px}#s3 .w{font-size:112px;margin-top:30px}#s3 .w2{font-size:150px;color:@@INK@@;background:@@IVORY@@;padding:12px 40px 22px;border-radius:16px;margin-top:30px}
#s4 .x{font-size:520px;line-height:.82;color:@@IVORY@@}#s4 .w{font-size:118px;margin-top:70px}
#s4 .ring{position:absolute;left:50%;top:46%;width:10px;height:10px;border:10px solid @@IVORY@@;border-radius:50%;transform:translate(-50%,-50%);opacity:0}
#s5 .w{font-size:172px}#s5 .t{font-size:150px;color:@@INK@@;background:@@IVORY@@;padding:12px 40px 22px;border-radius:16px;margin:30px 0 40px}
#s5 .u{font-family:'JetBrains Mono',monospace;font-weight:700;font-size:44px;color:#fff;white-space:nowrap}
#flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:8;pointer-events:none}
</style></head><body><div id="stage">
<div class="trim t"></div><div class="trim b"></div>
<section class="sc" id="s0"><img src="@@LOCKUP@@" alt=""><div class="k" data-in="0">SESSION 9 OF 9</div>
  <div class="d d1" data-in="1">@@HEAD@@</div><div class="d d2" data-in="2">TONIGHT</div></section>
<section class="sc" id="s1"><div class="grps">@@GA@@@@GB@@</div></section>
<section class="sc" id="s2"><div class="grps">@@GC@@@@GD@@</div></section>
<section class="sc" id="s3"><div class="k" data-in="0">THE TITLE RACE</div><div class="race">@@RACE@@</div>
  <div class="d w2" data-in="4">ONE CROWN</div></section>
<section class="sc" id="s4"><div class="ring"></div><div class="ring"></div><div class="d x" data-in="0">@@X@@</div><div class="d w" data-in="1">@@XW@@</div></section>
<section class="sc" id="s5"><div class="k" data-in="0">THE FINAL NIGHT</div><div class="d w" data-in="1">BE THERE</div>
  <div class="d t" data-in="2">@@TIME@@</div><div class="u" data-in="3">@@HOST@@</div></section>
<div id="flash"></div></div>
<script>
const DUR = @@DUR@@, SCENES = @@SCENES@@, HERO = @@HERO@@;
window.__dur = DUR; window.__scenes = SCENES; window.__hero = HERO;
const S = [...document.querySelectorAll('.sc')];
const ease = x => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
window.__seek = t => {
  let k = 0; SCENES.forEach((s, i) => { if (t >= s) k = i; });
  const lt = t - SCENES[k];
  S.forEach((el, i) => el.style.display = i === k ? 'flex' : 'none');
  const sc = S[k];
  // stagger: each [data-in] lands 0.07s after the one before (groups faster)
  const step = k === 1 || k === 2 ? 0.055 : 0.11;
  sc.querySelectorAll('[data-in]').forEach(el => {
    const n = +el.dataset.in + 1, p = ease((lt - n * step) / 0.22);
    el.style.opacity = p; el.style.transform = `translateX(${(1 - p) * (k === 1 || k === 2 ? 90 : 0)}px) scale(${k === 1 || k === 2 ? 1 : 1.25 - 0.25 * p})`;
  });
  const img = sc.querySelector('img'); if (img) { const p = ease(lt / 0.3); img.style.opacity = p; img.style.transform = `scale(${0.8 + 0.2 * p})`; }
  // the camera kicks on every hit and settles
  let kick = 0; HERO.forEach(h => { const d = t - h; if (d >= 0 && d < 0.35) kick = Math.max(kick, 1 - d / 0.35); });
  document.getElementById('stage').style.transform = `scale(${1 + 0.035 * kick})`;
  document.getElementById('flash').style.opacity = (0.28 * Math.max(0, 1 - lt / 0.09)).toFixed(3);
  if (k === 4) sc.querySelectorAll('.ring').forEach((r, i) => { const d = lt - i * 0.16, p = Math.max(0, Math.min(1, d / 0.7));
    r.style.width = r.style.height = (40 + p * 1400) + 'px'; r.style.opacity = d < 0 ? 0 : (0.55 * (1 - p)).toFixed(3); });
};
Promise.all([...document.fonts].map(f => f.load().catch(() => null))).then(() => document.fonts.ready).then(() => {
  // fit every display line to the frame's 940px measure, all scenes shown while measuring
  S.forEach(el => el.style.display = 'flex');
  document.querySelectorAll('.d').forEach(el => {
    let fs = parseFloat(getComputedStyle(el).fontSize);
    while (el.scrollWidth > 940 && fs > 40) { fs -= 2; el.style.fontSize = fs + 'px'; }
    if (el.scrollWidth > 940) throw new Error('cannot fit ' + el.textContent);
  });
  window.__seek(0); window.__ready = true; });
</script></body></html>"""


def main():
    rep = {
        "@@BUNDLE@@": bundle(), "@@BG@@": P["bg"], "@@DEEP@@": P["deep"], "@@FLAG@@": P["flag"],
        "@@IVORY@@": P["ivory"], "@@INK@@": P["ink"], "@@ROSE@@": P["rose"], "@@BAND@@": band(),
        "@@LOCKUP@@": lockup(), "@@HEAD@@": "FINAL ROUND" if is_final else f"NIGHT {ST['sessions'].index(night) + 1}",
        "@@GA@@": group_block(groups[0], 0), "@@GB@@": group_block(groups[1], 1),
        "@@GC@@": group_block(groups[2], 0), "@@GD@@": group_block(groups[3], 1),
        "@@RACE@@": race_block(),
        "@@X@@": "2X" if double else "ALL", "@@XW@@": "DOUBLE POINTS" if double else "TO PLAY FOR",
        "@@TIME@@": f"TONIGHT {TIME}", "@@HOST@@": CFG["host"],
        "@@DUR@@": json.dumps(DUR), "@@SCENES@@": json.dumps(SCENES), "@@HERO@@": json.dumps(HERO),
    }
    s = PAGE
    for a, b in rep.items():
        s = s.replace(a, b)
    assert "@@" not in s, re.findall(r"@@\w+@@", s)
    out = os.path.join(SP, "national-draw.html")
    open(out, "w", encoding="utf-8").write(s)
    json.dump({"dur": DUR, "scenes": SCENES, "hero": HERO, "wav": os.path.join(SP, "video", "national-draw.wav")},
              open(os.path.join(SP, "national-draw.cut.json"), "w"))
    faces = sum(1 for t in teams for pid in (t["p1Id"], t["p2Id"]) if PH.get(pid) or PLAYERS.get(pid, {}).get("photoUrl"))
    print(f"{today}: {NPAIRS} pairs, groups {''.join(groups)}, {faces}/{2 * NPAIRS} faces, "
          f"{'2X' if double else 'single'}, {TIME} -> {out} ({len(s) // 1024}KB)")


main()
