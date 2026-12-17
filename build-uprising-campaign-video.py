# -*- coding: utf-8 -*-
"""UPRISING — the comeback campaign film. 1080x1920, 18s, 132 bpm.

The owner, 17 Dec 2026, after two Fridays without a night: "we need to entice
players to join the uprising — create a cool campaign video, or tie it to
Heist". UPRISING keeps its own look (volt on black, Archivo wide italic) and
speaks to the Heist crowd as the Friday SIDE JOB: no partner, no crew.

   0.0  the gap      2 WEEKS. / NO UPRISING. / THAT ENDS FRIDAY.  (heartbeat)
   3.4  the ladder   Court 4 to Court 1 lights up, a dot climbs: COME ALONE. CLIMB.
   7.6  the facts    11 MATCHES · 11 PARTNERS · 4 COURTS · 1 LADDER  (one a beat)
  11.4  side job     HEIST CREW? NO PARTNER NEEDED. THIS IS YOUR SIDE JOB.
  14.6  the ask      the lockup · FRI 18 DEC · 16 PLACES · 7 OMR · 15 OMR VOUCHER

EVERY FORMAT NUMBER COMES FROM THE ENGINE (ops/uprising-facts.mjs) and the
event figures from uprising-social.json, whose date is an anchor rolled
forward a week at a time — the same rules as the announcement cards. No clock
time is printed, as on every UPRISING post.
  python3.13 build-uprising-campaign-video.py
  CUT=$SP/uprising-campaign.cut.json python3.13 build-heist-audio.py
  PAGE=uprising-campaign.html NAME=uprising-campaign WAV=uprising-campaign.wav node record-heist-video.mjs
"""
import base64, datetime, html, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
OUT = os.path.join(SP, "uprising-campaign.html")
CUT = os.path.join(SP, "uprising-campaign.cut.json")
W, H = 1080, 1920
DUR, BPM = 18.0, 132.0
SPB = 60.0 / BPM
SCENES = [0.0, 3.4, 7.6, 11.4, 14.6]
BEATS = [round(k * SPB, 3) for k in range(int(DUR / SPB) + 1) if k * SPB < DUR]
GAP = [0.35, 1.25, 2.15]
RUNGS = [3.4 + 0.5 + k * SPB for k in range(4)]
FACTS = [7.6 + 0.35 + k * 2 * SPB for k in range(4)]
SIDE = [11.4 + 0.25, 11.4 + 0.25 + 2 * SPB, 11.4 + 0.25 + 4 * SPB]
WORDS = {1: "ONE", 2: "TWO", 3: "THREE", 4: "FOUR"}


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def main():
    S = json.load(open(os.path.join(HERE, "uprising-social.json"), encoding="utf-8"))
    F = json.loads(subprocess.check_output(["node", os.path.join(HERE, "ops", "uprising-facts.mjs")], cwd=HERE))
    y, m, d = map(int, S["date"].split("-"))
    night, today = datetime.date(y, m, d), datetime.date.today()
    if S.get("cadence") == "weekly":
        while night < today:
            night += datetime.timedelta(days=7)
    if night < today:
        raise SystemExit(f"the night {night} is past — this film says FRIDAY")
    day = night.strftime("%a %-d %b").upper()
    soon = "TONIGHT" if night == today else "TOMORROW" if night == today + datetime.timedelta(days=1) else night.strftime("%A").upper()
    courts, matches, cap = F["courts"], F["matches"], min(S["cap"], F["players"])
    if not F.get("even"):
        raise SystemExit("matches each are uneven at this set-up — the film says the same number for everyone")
    win = F["win"]
    esc = html.escape
    logo = durl(os.path.join(HERE, "brand", "uprising", "uprising-lockup.png"), "image/png")
    facts = [f"{matches} MATCHES", f"{matches} PARTNERS", f"{courts} COURTS", "1 LADDER"]
    rungs = "".join(
        f'<div class="rung" id="r{c}" style="grid-row:{c}"><b class="mn">COURT {c}</b><span>WIN {win[str(c)]} PTS</span><i class="dot"></i></div>'
        for c in range(1, courts + 1))

    style = f"""
{bundle()}
:root{{--ink:#050505;--volt:#00F5C8;--volt2:#00B894;--sub:#F2F0F7;--dim:#8A8F9C;--gold:#FFC24A}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--ink);color:var(--sub);font-family:'Archivo',sans-serif}}
#bg{{position:absolute;inset:0;z-index:0;background:radial-gradient(90% 60% at 50% 45%,rgba(0,245,200,.10),transparent 70%),var(--ink)}}
#grid{{position:absolute;inset:-60px;z-index:1;opacity:.5;
  background-image:linear-gradient(rgba(0,245,200,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(0,245,200,.07) 1px,transparent 1px);background-size:90px 90px}}
#pulse{{position:absolute;inset:0;z-index:2;pointer-events:none;background:radial-gradient(50% 35% at 50% 50%,rgba(0,245,200,.28),transparent 70%);opacity:0}}
#flash{{position:absolute;inset:0;z-index:6;background:#CFFFF3;opacity:0;pointer-events:none}}
#grain{{position:absolute;inset:-40px;z-index:7;opacity:.09;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}}
.scene{{position:absolute;inset:0;z-index:3;display:none}}
.blk{{position:absolute;left:72px;right:72px}}
.c{{text-align:center}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500;text-transform:uppercase;letter-spacing:.18em}}
.mn{{font-family:'JetBrains Mono',monospace;font-weight:500}}
.h{{font-weight:900;font-stretch:125%;font-style:italic;text-transform:uppercase;line-height:.92;color:var(--sub)}}
.h em{{font-style:italic;color:var(--volt);text-shadow:0 0 40px rgba(0,245,200,.45)}}
.fitspan{{display:inline-block;white-space:nowrap}}
.kick{{font-size:28px;color:var(--volt)}}
.logo{{display:block;margin:0 auto;height:auto}}
/* 1 · the gap */
#s1a{{top:560px;font-size:210px}} #s1b{{top:830px;font-size:120px}} #s1c{{top:1030px;font-size:120px}}
#s1k{{top:1300px;font-size:28px;color:var(--dim)}}
/* 2 · the ladder */
#s2k{{top:240px}} #s2b{{top:300px;font-size:150px}}
#ladder{{top:560px;display:grid;grid-template-rows:repeat({courts},1fr);gap:22px;height:820px}}
.rung{{position:relative;display:flex;align-items:center;justify-content:space-between;padding:0 40px;border:3px solid rgba(0,245,200,.3);border-radius:14px;background:rgba(0,245,200,.03);overflow:hidden}}
.rung b{{font-size:44px;letter-spacing:.14em;color:var(--sub)}}
.rung span{{font-family:'JetBrains Mono',monospace;font-size:28px;color:var(--dim);letter-spacing:.1em}}
.rung[data-on]{{border-color:var(--volt);background:rgba(0,245,200,.12);box-shadow:0 0 30px rgba(0,245,200,.25) inset}}
.rung[data-on] span{{color:var(--volt)}}
.dot{{position:absolute;left:50%;top:50%;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;background:var(--volt);box-shadow:0 0 30px var(--volt);opacity:0}}
#s2c{{top:1440px;font-size:110px}}
/* 3 · the facts */
#s3k{{top:560px}}
#s3b{{top:640px;font-size:200px}}
#s3bar{{top:930px;height:10px;left:200px;right:200px;background:var(--volt);box-shadow:0 0 30px var(--volt);transform-origin:left center}}
#s3c{{top:1010px;font-size:44px;color:var(--sub);font-weight:700}}
/* 4 · side job */
#s4a{{top:430px;font-size:150px}}
#s4b{{top:680px;font-size:96px}}
#s4card{{top:900px;left:250px;right:250px;height:440px;border-radius:22px;border:4px solid var(--gold);
  background:linear-gradient(160deg,#1A1406,#0B0B0B 60%);display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 0 60px rgba(255,194,74,.25)}}
#s4card .mono{{font-size:24px;color:var(--gold)}}
#s4card b{{font-weight:900;font-stretch:125%;font-style:italic;font-size:86px;color:var(--gold);line-height:1;margin-top:14px}}
#s4card i{{font-style:normal;font-family:'JetBrains Mono',monospace;font-size:24px;color:var(--sub);margin-top:18px;letter-spacing:.12em}}
#s4c{{top:1430px;font-size:92px}}
/* 5 · the ask */
#s5logo{{top:280px}} #s5logo img{{width:820px}}
#s5a{{top:780px;font-size:56px;color:var(--volt)}}
#s5b{{top:880px;font-size:150px}}
#s5c{{top:1110px;font-size:34px;color:var(--sub)}}
#s5d{{top:1200px;font-size:34px;color:var(--gold)}}
#s5e{{top:1380px;font-size:44px;font-weight:800;color:var(--sub)}}
#s5f{{top:1500px;font-size:32px;color:var(--volt);letter-spacing:.12em}}
"""
    body = f"""
<div id="bg"></div><div id="grid"></div><div id="pulse"></div><div id="flash"></div>
<div class="scene" id="sc1">
  <div class="blk c h" id="s1a"><span class="fitspan">2 WEEKS.</span></div>
  <div class="blk c h" id="s1b"><span class="fitspan">NO UPRISING.</span></div>
  <div class="blk c h" id="s1c"><span class="fitspan">THAT ENDS <em>{esc(soon)}</em>.</span></div>
  <div class="blk c mono" id="s1k">UPRISING is back · {esc(day)}</div>
</div>
<div class="scene" id="sc2">
  <div class="blk c mono kick" id="s2k">{courts} courts · one ladder</div>
  <div class="blk c h" id="s2b"><span class="fitspan">COME <em>ALONE.</em></span></div>
  <div class="blk" id="ladder">{rungs}</div>
  <div class="blk c h" id="s2c"><span class="fitspan"><em>CLIMB.</em></span></div>
</div>
<div class="scene" id="sc3">
  <div class="blk c mono kick" id="s3k">Your night</div>
  <div class="blk c h" id="s3b"><span class="fitspan" id="s3bb" data-alts='{esc(json.dumps(facts))}'>{esc(facts[0])}</span></div>
  <div class="blk" id="s3bar"></div>
  <div class="blk c" id="s3c">New partner every round · win, go up</div>
</div>
<div class="scene" id="sc4">
  <div class="blk c h" id="s4a"><span class="fitspan">HEIST <em>CREW?</em></span></div>
  <div class="blk c h" id="s4b"><span class="fitspan">NO PARTNER NEEDED.</span></div>
  <div class="blk" id="s4card"><div class="mono">Friday · off the books</div><b>SIDE JOB</b><i>Come alone · climb to Court One</i></div>
  <div class="blk c h" id="s4c"><span class="fitspan">THIS IS <em>YOURS.</em></span></div>
</div>
<div class="scene" id="sc5">
  <div class="blk" id="s5logo"><img class="logo" src="{logo}" alt="UPRISING"></div>
  <div class="blk c mono" id="s5a">{esc(soon)} · {esc(day)}</div>
  <div class="blk c h" id="s5b"><span class="fitspan">{cap} <em>PLACES</em></span></div>
  <div class="blk c mono" id="s5c">{S['entry']} OMR in · Americano style</div>
  <div class="blk c mono" id="s5d">Champion · {S['championPrize']} OMR {esc(S.get('championPrizeKind', 'voucher'))}</div>
  <div class="blk c" id="s5e">Drop your name in the group</div>
  <div class="blk c mono" id="s5f">americano.urbanpadel.om</div>
</div>
<div id="grain"></div>
"""
    js = """
<script>
const DUR = %(dur)s, SCENES = %(scenes)s, GAP = %(gap)s, RUNGS = %(rungs)s, FACTS = %(facts)s, SIDE = %(side)s, SPB = %(spb)s, NC = %(nc)s;
window.__dur = DUR; window.__scenes = SCENES;
const E = id => document.getElementById(id);
const clamp = (x,a,b) => x < a ? a : x > b ? b : x;
const ease = u => 1 - Math.pow(1 - clamp(u,0,1), 3);
function enter(el, u, rise) { const e = ease(u); el.style.opacity = clamp(u * 1.6, 0, 1).toFixed(3);
  el.style.transform = 'translateY(' + ((1 - e) * (rise === undefined ? 30 : rise)).toFixed(2) + 'px)'; }
function slam(el, u) { el.style.opacity = clamp(u * 3, 0, 1).toFixed(3);
  el.style.transform = u < 1 ? 'scale(' + (1 + 0.1 * (1 - ease(u))).toFixed(4) + ')' : 'none'; }
const CUTS = [...SCENES, ...GAP, ...RUNGS, ...FACTS, ...SIDE];
function fitAll() {
  const sc = [...document.querySelectorAll('.scene')];
  sc.forEach(el => el.style.display = 'block');
  for (const s of document.querySelectorAll('.fitspan')) {
    const box = s.closest('.blk'), room = box.clientWidth; let px = parseFloat(getComputedStyle(box).fontSize);
    const keep = s.textContent, texts = s.dataset.alts ? JSON.parse(s.dataset.alts) : [keep];
    for (const tx of texts) { s.textContent = tx; while (s.getBoundingClientRect().width > room && px > 10) { px -= 2; box.style.fontSize = px + 'px'; } }
    s.textContent = keep;
    if (px <= 10) throw new Error('fit: ' + box.id);
  }
  sc.forEach(el => el.style.display = 'none');
}
function sceneAt(t) { let i = 0; for (let k = 0; k < SCENES.length; k++) if (t >= SCENES[k]) i = k; return i; }
function lastIdx(a, t) { let m = -1; for (let k = 0; k < a.length; k++) if (t >= a[k]) m = k; return m; }
window.__seek = function (t) {
  t = clamp(t, 0, DUR);
  const i = sceneAt(t), S = t - SCENES[i];
  document.querySelectorAll('.scene').forEach((el, k) => el.style.display = k === i ? 'block' : 'none');
  const cutAge = Math.min(...CUTS.map(c => t >= c ? t - c : 99));
  E('flash').style.opacity = (cutAge < 0.06 ? 0.14 * (1 - cutAge / 0.06) : 0).toFixed(3);
  // a heartbeat under the opening, a glow on every hit after
  const beat = i === 0 ? Math.max(0, Math.sin((t / (SPB * 2)) * Math.PI * 2)) : Math.max(0, 1 - cutAge / 0.35);
  E('pulse').style.opacity = (0.25 + 0.6 * beat).toFixed(3);
  E('grid').style.transform = 'translateY(' + (-(t * 30) %% 90).toFixed(1) + 'px)';
  E('grain').style.transform = 'translate(' + ((t * 137) %% 40 - 20).toFixed(1) + 'px,' + ((t * 91) %% 40 - 20).toFixed(1) + 'px)';
  if (i === 0) {
    slam(E('s1a'), (t - GAP[0]) / 0.2); slam(E('s1b'), (t - GAP[1]) / 0.2); slam(E('s1c'), (t - GAP[2]) / 0.2);
    enter(E('s1k'), (S - 2.6) / 0.4, 10);
  } else if (i === 1) {
    enter(E('s2k'), S / 0.4, 10); slam(E('s2b'), (S - 0.05) / 0.22);
    // the rungs light from the bottom court to Court 1, the dot climbing with them
    const on = lastIdx(RUNGS, t);
    for (let c = 1; c <= NC; c++) {
      const k = NC - c, el = E('r' + c);
      el.style.opacity = clamp((S - 0.2 - k * 0.06) / 0.2, 0, 1).toFixed(3);
      if (on >= k) el.setAttribute('data-on', ''); else el.removeAttribute('data-on');
      el.querySelector('.dot').style.opacity = on === k ? '1' : '0';
    }
    slam(E('s2c'), (t - RUNGS[NC - 1] - SPB) / 0.22);
  } else if (i === 2) {
    enter(E('s3k'), S / 0.4, 10);
    const m = Math.max(0, lastIdx(FACTS, t)), bb = E('s3bb');
    bb.textContent = JSON.parse(bb.dataset.alts)[m];
    slam(E('s3b'), (t - FACTS[m]) / 0.2);
    E('s3bar').style.transform = 'scaleX(' + ((m + ease((t - FACTS[m]) / 0.4)) / FACTS.length).toFixed(3) + ')';
    enter(E('s3c'), (S - 0.8) / 0.4, 10);
  } else if (i === 3) {
    slam(E('s4a'), (t - SIDE[0]) / 0.22);
    enter(E('s4b'), (t - SIDE[0] - 0.4) / 0.35, 16);
    const age = t - SIDE[1], card = E('s4card');
    card.style.opacity = clamp(age / 0.1, 0, 1).toFixed(3);
    card.style.transform = age < 0.5 ? 'perspective(1400px) rotateY(' + (90 * (1 - ease(age / 0.5))).toFixed(1) + 'deg)' : 'none';
    slam(E('s4c'), (t - SIDE[2]) / 0.22);
  } else {
    enter(E('s5logo'), S / 0.5, 20);
    enter(E('s5a'), (S - 0.35) / 0.4, 12);
    slam(E('s5b'), (S - 0.6) / 0.22);
    enter(E('s5c'), (S - 1.0) / 0.4, 12);
    enter(E('s5d'), (S - 1.25) / 0.4, 12);
    enter(E('s5e'), (S - 1.6) / 0.4, 12);
    enter(E('s5f'), (S - 1.9) / 0.4, 12);
  }
};
document.querySelectorAll('.scene').forEach(el => el.style.display = 'block');
Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => { fitAll(); window.__seek(0); window.__ready = true; });
window.__seek(0);
</script>
""" % {"dur": DUR, "scenes": json.dumps(SCENES), "gap": json.dumps(GAP), "rungs": json.dumps(RUNGS), "facts": json.dumps(FACTS),
       "side": json.dumps(SIDE), "spb": SPB, "nc": courts}
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>UPRISING — back on Friday</title>"
            "<style>" + style + "</style></head><body>" + body + js + "</body></html>")
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"dur": DUR, "bpm": BPM, "scenes": SCENES, "beats": BEATS, "hero": SCENES,
               "montage": sorted(GAP[1:] + RUNGS + FACTS[1:] + SIDE[1:]), "wav": os.path.join(SP, "video", "uprising-campaign.wav")}, open(CUT, "w"))
    caps = os.path.join(HERE, "brand", "uprising", "posts", "CAMPAIGN-CAPTION.txt")
    open(caps, "w", encoding="utf-8").write(f"""UPRISING — comeback campaign film ({day})

— WHATSAPP / STORY —

⬛🟩 *2 weeks. No UPRISING. That ends {soon.lower()}.* 🟩⬛
Come alone — new partner every round, {matches} matches each, {courts} courts, one ladder. Win and you go up.
Heist crew: no partner needed. This is your Friday side job.
💸 {S['entry']} OMR · 🏆 {S['championPrize']} OMR {S.get('championPrizeKind', 'voucher')} · ⚠️ {cap} places
Drop your name in the group 👇
https://americano.urbanpadel.om

— INSTAGRAM —

UPRISING is back {day.title()}. Come alone, climb to Court One. {matches} matches, {matches} partners, {courts} courts, one ladder. {cap} places.
#urbanplayground #padel #oman #muscat #uprising
""")
    print(f"built {OUT} · {day} ({soon}) · {courts} courts · {matches} matches · {cap} places")


if __name__ == "__main__":
    main()
