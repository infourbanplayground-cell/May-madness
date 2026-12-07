# -*- coding: utf-8 -*-
"""Muscat Heist — a teaser CUT FROM THE OWNER'S OWN ANIMATED CLIPS, 1080x1920, 19.5s.

The owner, 7 Dec 2026, after EP.02: "give me the script and prompts, I can
generate and animate the photos". The script and the prompts are in
brand/heist/nights/ep03/STORYBOARD.md; this cuts the clips they made to the
beat, lays the type on (never inside the pictures), pins all of the last
night's players onto the surveillance board, and scores it.

   0.0  rooftop         EP.03 · THE RECON
   2.5  the champions   THE LAST JOB · OMER & QUSAI
   5.0  the smash       9–5 · THE FINAL
   6.5  so close        AAMIR & HAMED CAME THIS CLOSE.   (a STILL: both clips
                        drifted into photo-realism, the first frame did not)
   8.5  four 6–5s       one second each, the two pairs named
  12.5  the board       40 WALKED IN. — the players' photos pinned, row by row
  16.5  the ask         WHO'S NEXT? · the date · bring a partner · the link

Every figure is READ from the stored night (the final's score, the 6–5
knockouts, who played) and the builder refuses if the night disagrees with
the shot list. The next night's date and time come from heist-season.json.

  STATE=<state.json> CLIPS=<dir of shot-N.mov> PORTRAITS=<dir> python3.13 build-heist-clip-teaser.py
"""
import base64
import datetime
import html
import io
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
CLIPS = os.environ.get("CLIPS") or os.path.join(SP, "ep03in")
PORTRAITS = os.environ.get("PORTRAITS") or os.path.join(SP, "portraits")
WORK = os.path.join(SP, "clip-teaser")
os.makedirs(WORK, exist_ok=True)
NIGHT = os.environ.get("NIGHT", "2026-12-07")

W, H, FPS, DUR = 1080, 1920, 30, 19.5
# shot, file, in-point (s), length on screen (s), speed
SHOTS = [
    ("s1", "shot-1.mov", 0.6, 2.5, 1.0),
    ("s2", "shot-2.mov", 1.2, 2.5, 1.0),
    ("s3", "shot-3.mov", 0.9, 1.5, 1.0),
    ("s4", "shot-4.mov", None, 2.0, 1.0),     # still: first frame, pushed in
    ("s5", "shot-5.mov", 1.6, 1.0, 1.0),
    ("s6", "shot-6.mov", 2.0, 1.0, 1.0),
    ("s7", "shot-7.mov", 1.5, 1.0, 1.0),
    ("s8", "shot-8.mov", 1.5, 1.0, 1.0),
    ("s9", "shot-9.mov", 5.0, 2.5, 2.0),      # the pull-back, double speed
    ("s9h", "shot-9.mov", "last", 4.5, 1.0),  # held on the full wall
]
STARTS = []
_t = 0.0
for s in SHOTS:
    STARTS.append(round(_t, 3))
    _t += s[3]
assert abs(_t - DUR) < 1e-6, _t
SCENES = [0.0, 2.5, 6.5, 12.5, 16.5]
MONT = [5.0, 8.5, 9.5, 10.5, 11.5]


def durl(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def font_face(fam, path, weight=400, style="normal"):
    return (f"@font-face{{font-family:'{fam}';src:url({durl(path, 'font/woff2')}) format('woff2');"
            f"font-weight:{weight};font-style:{style}}}")


# ── the facts, read off the night ─────────────────────────────────────────
def facts():
    st = json.load(open(os.environ["STATE"]))["state"]
    s = next(x for x in st["sessions"] if x["date"] == NIGHT)
    if not s.get("completed"):
        raise SystemExit(f"{NIGHT} is not completed")
    P = {p["id"]: p["name"] for p in st["players"]}
    T = {t["id"]: t for t in s["teams"]}
    first = lambda pid: P[pid].split(" ")[0]
    pair = lambda tid: f"{first(T[tid]['p1Id'])} & {first(T[tid]['p2Id'])}".upper()
    b = s["bracket"]
    fin = b["final"]
    w, l = (fin["team1Id"], fin["team2Id"]) if fin["winner"] == "team1" else (fin["team2Id"], fin["team1Id"])
    hi, lo = max(fin["score"]["t1"], fin["score"]["t2"]), min(fin["score"]["t1"], fin["score"]["t2"])
    rounds = [("PLAY-OFF", m) for m in b.get("r16") or []] + [("QUARTER-FINAL", m) for m in b["qf"]] + [("SEMI-FINAL", m) for m in b["sf"]]
    close = []
    for lab, m in rounds:
        sc = m.get("score") or {}
        if m.get("winner") and abs(sc.get("t1", 0) - sc.get("t2", 0)) == 1 and max(sc["t1"], sc["t2"]) == 6:
            a, c = (m["team1Id"], m["team2Id"]) if m["winner"] == "team1" else (m["team2Id"], m["team1Id"])
            close.append((lab, pair(a), pair(c)))
    players = [pid for t in s["teams"] for pid in (t["p1Id"], t["p2Id"])]
    return {"champ": pair(w), "runner": pair(l), "final": f"{hi}–{lo}", "close": close,
            "players": players, "names": {pid: first(pid) for pid in players}, "nights": st}


F = facts()
if F["champ"] != "OMER & QUSAI" or F["runner"] != "AAMIR & HAMED":
    raise SystemExit(f"the shots show Omer & Qusai beating Aamir & Hamed; the night says {F['champ']} v {F['runner']}")
if len(F["close"]) != 4:
    raise SystemExit(f"the cut has four 6–5 shots; the night has {len(F['close'])}")
missing = [p for p in F["players"] if not os.path.exists(os.path.join(PORTRAITS, p + ".jpg"))]
if missing:
    raise SystemExit(f"no portrait for {missing}")

S = json.load(open(os.path.join(HERE, "heist-season.json")))
nights = S["nights"]
nxt = next(d for d in nights if d > NIGHT)
ep = S["episodes"][nights.index(nxt)]
nd = datetime.date.fromisoformat(nxt)
WHEN = nd.strftime("%a %-d %b").upper()
CLOCK = os.environ.get("CLOCK", "5:30 PM")
HOST = S.get("host", "heist.urbanpadel.om")
NPL = len(F["players"])
WORDS = {40: "FORTY", 32: "THIRTY-TWO", 36: "THIRTY-SIX", 44: "FORTY-FOUR"}


# ── 1 · the picture: every clip trimmed, cropped to 9:16, joined ──────────
def base_video():
    parts = []
    for k, (sid, fn, tin, dur, spd) in enumerate(SHOTS):
        src = os.path.join(CLIPS, fn)
        out = os.path.join(WORK, f"{k:02d}-{sid}.mp4")
        fit = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
               f"setsar=1,fps={FPS},eq=saturation=1.06")
        n = int(round(dur * FPS))
        if tin is None or tin == "last":
            # a still: the first frame (s4) or the last (the held board),
            # pushed in very slowly so it is not dead on screen
            if tin is None:
                pick = ["-ss", "0.03"]
            else:
                pick = ["-sseof", "-0.08"]
            png = os.path.join(WORK, f"{sid}.png")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *pick, "-i", src, "-frames:v", "1",
                            "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}", png], check=True)
            z = 0.06 if tin is None else 0.025
            vf = (f"scale={W*2}:{H*2}:flags=lanczos,zoompan=z='1+{z}*on/{n}':x='iw/2-(iw/zoom/2)':"
                  f"y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},setsar=1,eq=saturation=1.06")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", png, "-vf", vf,
                            "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True)
        else:
            vf = f"setpts=(PTS-STARTPTS)/{spd},{fit}"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(tin), "-i", src, "-vf", vf, "-an",
                            "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True)
        got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                                  "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip())
        if got != n:
            raise SystemExit(f"{sid}: {got} frames, wanted {n} (the clip is too short from {tin}s)")
        parts.append(out)
    lst = os.path.join(WORK, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(WORK, "base.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", base], check=True)
    return base


# ── 2 · the type and the board, as a page driven by __seek(t) ─────────────
def photo(pid):
    im = Image.open(os.path.join(PORTRAITS, pid + ".jpg")).convert("RGB")
    w, h = im.size
    im = im.crop((0, 0, w, int(h * 0.80)))         # the painted name banner sits in the bottom fifth
    im = im.resize((220, int(220 * im.size[1] / w)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def page():
    esc = html.escape
    hf = os.path.join(HERE, "brand", "heist", "fonts")
    faces = "".join([font_face("Barlow", os.path.join(hf, "Barlow-normal-700-latin.woff2"), 700),
                     font_face("Barlow", os.path.join(hf, "Barlow-normal-800-latin.woff2"), 800),
                     font_face("Kaushan", os.path.join(hf, "KaushanScript-normal-400-latin.woff2"))])
    logo = durl(os.path.join(HERE, "brand", "heist", "heist-logo.webp"), "image/webp")

    # the board: 5 x 8 polaroids, landing a row at a time
    cols, rows = 5, (NPL + 4) // 5
    pins = []
    for i, pid in enumerate(F["players"]):
        r, c = divmod(i, cols)
        x = 70 + c * 190 + (12 if r % 2 else 0)
        y = 520 + r * 138
        rot = ((i * 37) % 11 - 5) * 0.9
        land = 15.0 + r * 0.17 + c * 0.03     # once the board has stopped moving
        pins.append(f'<div class="pin" data-in="{land:.2f}" style="left:{x}px;top:{y}px;--r:{rot:.1f}deg">'
                    f'<img src="{photo(pid)}" alt=""><b>{esc(F["names"][pid])}</b><i></i></div>')

    close_html = ""
    for k, (lab, a, c) in enumerate(F["close"]):
        t0 = STARTS[4 + k]
        close_html += (f'<div class="blk six" data-in="{t0}" data-out="{t0 + 1.0}">'
                       f'<div class="k">{esc(lab)}</div><div class="h big fit">6–5</div>'
                       f'<div class="pr fit"><b>{esc(a)}</b></div><div class="pr2 fit">beat {esc(c)}</div></div>')

    css = f"""
{bundle()}
{faces}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
body{{font-family:'Barlow',sans-serif;color:#F6EAD3;-webkit-font-smoothing:antialiased}}
.blk{{position:absolute;left:60px;right:60px;opacity:0}}
.h{{font-family:'Archivo',sans-serif;font-variation-settings:'wdth' 72,'wght' 900;text-transform:uppercase;
  line-height:.9;white-space:nowrap;letter-spacing:-.01em;text-shadow:0 6px 30px rgba(7,4,13,.75),0 2px 0 rgba(7,4,13,.5)}}
.k{{font-weight:800;font-size:34px;letter-spacing:.24em;text-transform:uppercase;color:#FF8A3D;
  text-shadow:0 2px 14px rgba(7,4,13,.9)}}
.fit{{display:block;white-space:nowrap}}
.pink{{color:#FF2D78}}
.c{{text-align:center}}
.shade{{position:absolute;left:0;right:0;opacity:0;pointer-events:none}}
#topshade{{top:0;height:760px;background:linear-gradient(rgba(7,4,13,.72),rgba(7,4,13,0))}}
#botshade{{bottom:0;height:820px;background:linear-gradient(rgba(7,4,13,0),rgba(7,4,13,.8))}}
#scrim{{inset:0;height:auto;top:0;bottom:0;background:rgba(7,4,13,.78)}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0}}
/* 1 */
#t1{{top:250px}} #t1 .h{{font-size:190px;margin-top:10px}}
/* 2 */
#t2{{top:1380px}} #t2 .h{{font-size:150px;margin-top:12px}}
/* 3 */
#t3{{top:1330px}} #t3 .h{{font-size:330px}}
/* 4 */
#t4{{top:1350px}} #t4 .h{{font-size:140px}} #t4 .sub{{font-size:84px;margin-top:14px}}
/* 6–5 */
.six{{top:230px}} .six .big{{font-size:300px;margin-top:4px}}
.six .pr{{font-family:'Archivo',sans-serif;font-variation-settings:'wdth' 80,'wght' 900;font-size:64px;margin-top:18px;
  text-shadow:0 3px 18px rgba(7,4,13,.9)}}
.six .pr2{{font-weight:700;font-size:40px;letter-spacing:.06em;text-transform:uppercase;margin-top:6px;color:#F6EAD3;
  text-shadow:0 2px 14px rgba(7,4,13,.95)}}
/* the board */
#t9{{top:230px}} #t9 .h{{font-size:150px}}
.pin{{position:absolute;width:150px;padding:8px 8px 6px;background:#F3EBDD;border-radius:3px;opacity:0;
  box-shadow:0 10px 22px rgba(0,0,0,.55);transform:rotate(var(--r))}}
.pin img{{display:block;width:134px;height:96px;object-fit:cover;object-position:center 12%}}
.pin b{{display:block;font-family:'Kaushan',cursive;font-weight:400;font-size:21px;line-height:1.15;color:#1A0F14;
  text-align:center;white-space:nowrap;overflow:hidden;text-overflow:clip}}
.pin i{{position:absolute;top:-9px;left:50%;width:18px;height:18px;margin-left:-9px;border-radius:50%;
  background:radial-gradient(circle at 35% 35%,#ff6a8a,#C0123F 60%,#6d0620);box-shadow:0 3px 5px rgba(0,0,0,.5)}}
/* the ask */
#t10{{top:620px}} #t10 .h{{font-size:200px}}
#t11{{top:930px}}
#t11 .when{{font-family:'Archivo',sans-serif;font-variation-settings:'wdth' 80,'wght' 900;font-size:96px;line-height:1}}
#t11 .clock{{font-weight:800;font-size:46px;letter-spacing:.14em;margin-top:16px;color:#FF8A3D}}
#t11 .bring{{font-weight:800;font-size:40px;letter-spacing:.2em;margin-top:44px}}
#t12{{top:1330px}} #t12 img{{display:block;margin:0 auto;width:380px}}
#t12 .url{{font-weight:700;font-size:36px;letter-spacing:.12em;margin-top:18px;text-align:center}}
"""
    body = f"""
<div class="shade" id="topshade"></div><div class="shade" id="botshade"></div>
{''.join(pins)}
<div class="shade" id="scrim"></div>
<div class="blk" id="t1" data-in="0.25" data-out="2.5"><div class="k">{esc(ep['code'])} · Muscat Heist</div>
  <div class="h fit">{esc(ep['title'])}</div></div>
<div class="blk" id="t2" data-in="2.75" data-out="5.0"><div class="k">The last job</div>
  <div class="h fit">{esc(F['champ'])}</div></div>
<div class="blk c" id="t3" data-in="5.05" data-out="6.5"><div class="k">The final</div>
  <div class="h">{esc(F['final'])}</div></div>
<div class="blk" id="t4" data-in="6.65" data-out="8.5"><div class="h fit">{esc(F['runner'])}</div>
  <div class="h sub fit">came <span class="pink">this</span> close.</div></div>
{close_html}
<div class="blk c" id="t9" data-in="12.7" data-out="16.5"><div class="k">The recon</div>
  <div class="h fit">{esc(WORDS.get(NPL, str(NPL)))} WALKED IN.</div></div>
<div class="blk c" id="t10" data-in="16.6" data-out="99"><div class="h fit">Who's <span class="pink">next?</span></div></div>
<div class="blk c" id="t11" data-in="17.1" data-out="99"><div class="when fit">{esc(ep['code'])} · {esc(WHEN)}</div>
  <div class="clock">{esc(CLOCK)}</div><div class="bring">Bring a partner</div></div>
<div class="blk" id="t12" data-in="17.5" data-out="99"><img src="{logo}" alt="Muscat Heist"><div class="url">{esc(HOST)}</div></div>
<div id="flash"></div>
"""
    js = """
<script>
const HERO = %(hero)s, MONT = %(mont)s;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const ease = u => 1 - Math.pow(1 - clamp(u, 0, 1), 3);
function fitAll() {
  document.querySelectorAll('.fit').forEach(el => {
    const box = el.parentElement.clientWidth;
    let fs = parseFloat(getComputedStyle(el).fontSize);
    el.style.display = 'inline-block';
    while (el.scrollWidth > box && fs > 20) { fs -= 2; el.style.fontSize = fs + 'px'; }
    el.style.display = 'block';
  });
}
window.__seek = t => {
  document.querySelectorAll('.blk').forEach(el => {
    const a = +el.dataset.in, b = +(el.dataset.out || 99);
    const u = (t - a) / 0.28, v = (b - t) / 0.12;
    const o = t < a || t >= b ? 0 : Math.min(ease(u), clamp(v, 0, 1));
    el.style.opacity = o;
    el.style.transform = `translateY(${(1 - ease(u)) * 34}px)`;
  });
  document.querySelectorAll('.pin').forEach(el => {
    const u = (t - +el.dataset.in) / 0.22;
    const s = t < +el.dataset.in ? 1.6 : 1 + 0.6 * (1 - ease(u));
    el.style.opacity = t < +el.dataset.in ? 0 : clamp(u * 2, 0, 1);
    el.style.transform = `rotate(var(--r)) scale(${s})`;
  });
  const sh = (id, on) => document.getElementById(id).style.opacity = on;
  const top = (t >= 0.2 && t < 2.5) || (t >= 8.5 && t < 16.5);
  const bot = (t >= 2.5 && t < 8.5);
  sh('topshade', top ? 1 : 0); sh('botshade', bot ? 1 : 0);
  sh('scrim', t < 16.5 ? 0 : clamp((t - 16.5) / 0.3, 0, 1));
  let f = 0;
  for (const h of HERO.concat(MONT)) if (t >= h && t < h + 0.1) f = Math.max(f, 0.35 * (1 - (t - h) / 0.1));
  document.getElementById('flash').style.opacity = t < 0.05 ? 0 : f;
};
window.__ready = document.fonts.ready.then(() => { fitAll(); window.__seek(0); return true; });
</script>""" % {"hero": json.dumps(SCENES), "mont": json.dumps(MONT)}
    out = os.path.join(WORK, "overlay.html")
    open(out, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}{js}</body></html>")
    return out


if __name__ == "__main__":
    base = base_video()
    ov = page()
    beats = [round(k * 0.5, 3) for k in range(int(DUR / 0.5))]
    json.dump({"dur": DUR, "bpm": 120.0, "scenes": SCENES, "beats": beats, "hero": SCENES, "montage": MONT,
               "wav": os.path.join(SP, "video", "heist-clip-teaser.wav")},
              open(os.path.join(SP, "heist-clip-teaser.cut.json"), "w"))
    print(f"base {base}\noverlay {ov}\nnext: {ep['code']} {ep['title']} {WHEN} · {NPL} players · 6–5s {F['close']}")
