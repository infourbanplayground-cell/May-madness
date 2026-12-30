#!/usr/bin/env python3
"""The season's closing carousel: puts the paintings, names and points into ops/heist-carousel3d.py's wall. Every figure is the app's own table.
python3 ops/heist-carousel.py <work: c.ttf w.ttf> <3D dir> <art dir> <standings.json> <state.json> <out dir>      standings = node ops/heist-standings.mjs state.json standings.json
<art dir>: ep01.jpg.. (each night's champions), l-ep0N-<id>.jpg (a champion's own painting, the newest is used; else ../portraits/<id>.jpg), medal.png.   DRAFT=1 = allowed before the final is played"""
import glob, json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK, B3, ART, ST, STATE, OUT = sys.argv[1:7]; W, H, f32 = 1080, 1350, np.float32; os.makedirs(OUT, exist_ok=True); INK = f32((8, 16, 30)) / 255
d = json.load(open(STATE)); d = d.get("state", d); P = {p["id"]: p["name"].strip() for p in d["players"]}; T = json.load(open(ST)); T = T.get("table") or T.get("rows") or T; NT = sorted((s for s in d["sessions"] if s["date"].startswith("2026-12")), key=lambda s: s["date"]); MP = json.load(open(f"{B3}/map.json"))
won = lambda s: ((s.get("bracket") or {}).get("final") or {}).get("winner")
if not os.environ.get("DRAFT"): assert len(NT) == 9 and all(won(s) for s in NT), "the season is not over"
def champs(s): f = s["bracket"]["final"]; t = next(t for t in s["teams"] if t["id"] == f[f["winner"] + "Id"]); return [t["p1Id"], t["p2Id"]]
first = lambda i: P[i].split()[0].upper(); top = [(r["id"], r["name"].strip().upper(), int(r["pts"])) for r in T[:10]]; assert top[0][2] > top[1][2] or os.environ.get("DRAFT"), "level on points at the top: ask the owner"
TX = dict(head="THE VAULT IS OPEN", table="THE FINAL TABLE", nights="NINE NIGHTS. NINE BOXES.", thanks="THANK YOU, CREW", next="THIS BOX OPENS 1 JANUARY")
for k, i in (("1", 0), ("2", 1), ("3", 2)): TX["n" + k] = top[i][1]; TX["q" + k] = ("THE CHAMPION   " if k == "1" else "SECOND   " if k == "2" else "THIRD   ") + f"{top[i][2]} POINTS"
for n, s in enumerate(NT): TX[f"en{n + 1}"] = " & ".join(first(i) for i in champs(s)) if won(s) else "TONIGHT"
def paint(k):
    if k == "glow": return None
    if k[0] == "e": f = f"{ART}/ep0{k[1:]}.jpg"
    else: i = top[int(k[1]) - 1][0]; g = sorted(glob.glob(f"{ART}/l-ep*-{i}.jpg")); f = g[-1] if g else f"{ART}/../../portraits/{i}.jpg"
    return cv2.imread(f) if os.path.exists(f) else None
SS = 2
def tile(w, h, rows):
    im = Image.new("L", (w, h)); dr = ImageDraw.Draw(im)
    for s, z, x, an, mw in rows:
        while True:
            ft = ImageFont.truetype(f"{WK}/c.ttf", z); b = ft.getbbox(s)
            if b[2] - b[0] <= mw: break
            z -= 2
        c = ft.getbbox("H"); y = (h - c[1] - c[3]) / 2; X = x - (b[0] + b[2]) / 2 if an == "m" else x - b[0] if an == "l" else x - b[2]; dr.text((X, y), s, font=ft, fill=255)
    return np.asarray(im, f32) / 255
warp = lambda im, q: cv2.warpPerspective(im, cv2.getPerspectiveTransform(f32([[0, 0], [im.shape[1], 0], [im.shape[1], im.shape[0]], [0, im.shape[0]]]), f32(q)), (W, H), flags=cv2.INTER_AREA)
for n in range(7):
    q = cv2.imread(f"{B3}/s{n}.png", -1).astype(f32) / 255; q[..., :3] *= q[..., 3:]; q = np.clip(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); al = q[..., 3:]; o = q[..., :3].copy(); bg = np.zeros((H, W, 3), f32)
    for p in MP[n]["pics"]:
        h = 1400 if p["w"] > 1 else 760; w = int(h * p["w"] / p["h"]); a = paint(p["key"])
        if a is None:
            yy, xx = np.mgrid[0:h, 0:w].astype(f32); r = np.hypot((xx - w / 2) / w, (yy - h * .5) / h); a = np.exp(-(r / .42) ** 2)[..., None] * f32((.16, .46, .92)) + f32((.02, .06, .14))
            if p["key"] == "glow": m = cv2.imread(f"{ART}/medal.png", -1).astype(f32) / 255; z = h * 1.04 / m.shape[0]; m = cv2.resize(m, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); y0 = max(0, m.shape[0] - h) ; m = m[y0:y0 + h]; x = int(w * float(os.environ.get("MX", .70)) - m.shape[1] / 2); c = np.zeros((h, w, 4), f32); xa, xb = max(0, x), min(w, x + m.shape[1]); c[:m.shape[0], xa:xb] = m[:, xa - x:xb - x]; a = a * (1 - c[..., 3:]) + c[..., :3] * c[..., 3:] * 1.1
        else: a = a.astype(f32) / 255; z = max(w / a.shape[1], h / a.shape[0]); a = cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); x, y = (a.shape[1] - w) // 2, int((a.shape[0] - h) * .25); a = a[y:y + h, x:x + w]
        yy, xx = np.mgrid[0:h, 0:w].astype(f32); e = np.clip(np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / (.09 * h), 0, 1); bg = np.maximum(bg, warp(a * (.42 + .58 * e)[..., None], p["q"]))
    for p in MP[n]["plates"]:
        s = TX.get(p["key"], ""); w, h = int(p["w"] * 474 * SS), int(p["h"] * 474 * SS); pad = int(.09 * 474 * SS)
        if p["key"] in ("table",) or p["key"][0] != "t": rows = [(s, int(h * (.80 if p["h"] < .2 else .62)), w / 2, "m", w - 2 * pad * (.45 if p["w"] < .7 else 1))]
        elif p["key"] == "thanks": rows = [(s, int(h * .5), w / 2, "m", w - 2 * pad)]
        else: i = int(p["key"][1:]) - 1; z = int(h * .72); rows = [(str(i + 1), z, pad * 1.5, "m", 200), (top[i][1], z, pad * 2.9, "l", w * .66), (str(top[i][2]), z, w - pad, "r", 300)]
        a = warp(tile(w, h, rows), p["q"])[..., None] * al; m = cv2.GaussianBlur(warp(np.ones((h, w), f32), p["q"]), (0, 0), 1)[..., None] * al; g = p["key"] in ("t1", "n1", "q1"); lum = o.mean(2, keepdims=True); o = o * (1 - m) + m * np.clip(lum * .55 + .36, 0, 1) * (f32((.30, .66, 1.0)) if g else f32((.50, .76, .96))); hl = np.roll(a, 2, 0); o = np.clip(o + (hl - a).clip(0, 1) * .25, 0, 1.2); o = o * (1 - a * .94) + INK * a * .94
    o = o + bg * (1 - al)
    if n in (0, 6):      # the club and the season, painted on the wall
        L = cv2.imread(R + "brand/heist/heist-logo.png", -1).astype(f32) / 255; hh = 290 if n == 0 else 0
        if hh: z = hh / L.shape[0]; L = cv2.resize(L, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); y, x = 28, (W - L.shape[1]) // 2; k = L[..., 3:]; o[y:y + hh, x:x + L.shape[1]] = o[y:y + hh, x:x + L.shape[1]] * (1 - k) + L[..., :3] * k
    b = np.clip(o - .82, 0, 1); o = o + cv2.GaussianBlur(b, (0, 0), 12) * .5; o = np.clip(o + np.random.default_rng(n).normal(0, .010, (H, W, 1)), 0, 1); cv2.imwrite(f"{OUT}/slide-{n + 1}.jpg", (o * 255).astype(np.uint8), [1, 95]); print(n + 1, end=" ", flush=True)
print([t[1:] for t in top]); print({k: v for k, v in TX.items() if k.startswith("en")})
