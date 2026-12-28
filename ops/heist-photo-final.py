#!/usr/bin/env python3
"""EP.08's final film, version 2: the REAL photo of the four finalists as a movie trailer (owner on the pen drawing: "too comicy"). The court is dark, all four
stand at the net, a light finds the finalists, and when the track opens up the gold lamps come on for the champions. People are the photo's own pixels, cut out; only the place around them is relit.
  python3 ops/heist-photo-final.py <work> <photo.jpg> <cutout.png> frames [n,n,..] | mix out.mp4      <work>: now.json, c.ttf w.ttf, ../mus/76.mp3 (Mixkit)"""
import json, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(1)
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK, PH, CU = sys.argv[1:4]; FPS = 30; W, H = 1080, 1920; OUT = f"{WK}/pf-" + ("champs" if os.environ.get("CHAMPS") else "final")
CH = os.environ.get("CHAMPS"); TB, L, DUR, T0 = (0, 2.6, 10.2, 20.62) if CH else (3.3, 6.6, 14.6, 20.62)      # CHAMPS=1: the winners alone, dark until the track opens up
N = int(DUR * FPS)                                  # T0: where the track opens up
d = json.load(open(f"{WK}/now.json"))["state"]; PL = {p["id"]: p["name"] for p in d["players"]}; S = next(x for x in d["sessions"] if x["date"] == "2026-12-28"); TM = {t["id"]: t for t in S["teams"]}; B = S["bracket"]; F = B["final"]
nm = lambda i: PL[i].split()[0].upper()
RIGHT = next(t for t in (F["team1Id"], F["team2Id"]) if "p_my657xvc_sb1x2" in (TM[t]["p1Id"], TM[t]["p2Id"])); LEFT = next(t for t in (F["team1Id"], F["team2Id"]) if t != RIGHT)
assert F["winner"] == {F["team1Id"]: "team1", F["team2Id"]: "team2"}[RIGHT], "the champions are the pair on the right of the photo"; HI, LO = max(F["score"].values()), min(F["score"].values())
V = json.load(open(R + "heist-season.json")); ss = lambda x: (lambda v: v * v * (3 - 2 * v))(np.clip(x, 0, 1)); f32 = np.float32
FLOOR = 1610                                                                                 # where the court starts, in the photo
def text(s, f, z, col=(246, 238, 224), track=0, maxw=940):
    while 1:
        q = ImageFont.truetype(f"{WK}/{f}.ttf", z); w = sum(q.getlength(c) + track * z for c in s) - track * z
        if w <= maxw: break
        z -= 2
    im = Image.new("RGBA", (W, int(z * 1.5)), tuple(col) + (0,)); g = ImageDraw.Draw(im); x = (W - w) / 2
    for c in s: g.text((x, z * .75), c, tuple(col) + (255,), ImageFont.truetype(f"{WK}/{f}.ttf", z), anchor="lm"); x += q.getlength(c) + track * z
    return np.asarray(im).astype(f32)
def start():
    global FG, AL, BG, RIM, FOG, TX, LOGO, DUST, YY, XX
    p = cv2.imread(PH).astype(f32); h, w = p.shape[:2]; a = cv2.imread(CU, -1)[..., 3].astype(f32) / 255; a = np.clip((a - .5) * 2.4, 0, 1)
    core = (cv2.erode(a, np.ones((7, 7))) > .98).astype(f32); b = cv2.GaussianBlur(p * core[..., None], (0, 0), 6); bw = cv2.GaussianBlur(core, (0, 0), 6)[..., None]; k = np.clip((core * 4), 0, 1)[..., None]
    FG = np.where(bw > .02, p * k + b / np.maximum(bw, .02) * (1 - k), p)                      # no pale fringe from the old background
    y, x = np.mgrid[0:h, 0:w].astype(f32); net = (x > 740 - 0) & (x < 1000) & (y > 1660) & (a > 0); 
    hole = cv2.GaussianBlur((a > .02).astype(f32), (0, 0), 3) > .02; back = p.copy(); m = (~hole).astype(f32)
    num = cv2.GaussianBlur(p * m[..., None], (0, 0), 26); den = cv2.GaussianBlur(m, (0, 0), 26)[..., None]; back = np.where(hole[..., None], num / np.maximum(den, 1e-3), p)
    wall = cv2.GaussianBlur(back, (0, 0), 11); g = wall.mean(2, keepdims=True); wall = (g * .75 + wall * .25) * f32([.30, .17, .13]) * (.35 + .65 * ss((y - 470) / 500))[..., None]
    q = ss((y - FLOOR + 14) / 26)[..., None]; pool = np.exp(-(((x - w / 2) / 1050) ** 2 + ((y - 2250) / 520) ** 2)); fl = p * (.16 + .42 * pool)[..., None] * f32([.86, .9, 1.05]); BG = wall * (1 - q) + fl * q
    AL = a; e = np.clip(a - cv2.GaussianBlur(cv2.erode(a, np.ones((5, 5))), (0, 0), 5), 0, 1) * a; RIM = np.dstack([e * (1 - ss((y - 1500) / 500))] * 1).squeeze()
    r = np.random.default_rng(5); FOG = [cv2.GaussianBlur(cv2.resize(r.random((n, n * 2), f32), (2400, 1300), interpolation=cv2.INTER_CUBIC), (0, 0), 24) for n in (5, 8, 13)]; FOG = [np.clip((v - v.mean()) / v.std() * .22 + .42, 0, 1.2) for v in FOG]
    PK = (255, 70, 130); lo = Image.open(R + "brand/heist/heist-logo.png").convert("RGBA"); LOGO = np.asarray(lo.resize((250, int(250 * lo.height / lo.width)), Image.LANCZOS)).astype(f32)
    TX = dict(cha=text("CHAMPIONS", "c", 220, (255, 205, 96), maxw=930), beat=text(f"{HI}–{LO}  IN THE FINAL", "w", 44, (255, 205, 96), .1), nam=text(" & ".join(nm(TM[LEFT][k]) for k in ("p1Id", "p2Id")), "c", 128), nac=text(" & ".join(nm(TM[RIGHT][k]) for k in ("p1Id", "p2Id")), "c", 150), l1=text(nm(TM[LEFT]["p1Id"]), "c", 128), l2=text(nm(TM[LEFT]["p2Id"]), "c", 128), r1=text(nm(TM[RIGHT]["p1Id"]), "c", 128), r2=text(nm(TM[RIGHT]["p2Id"]), "c", 128),
        fin=text("THE FINAL", "c", 236, maxw=930), ton=text("EPISODE 8  ·  NO WAY BACK", "w", 40, (255, 168, 90), .12), win=text("WINNERS TAKE THE SCORE", "c", 170, maxw=930), vou=text(f"{V['voucher']} OMR VOUCHER EACH", "w", 40, (255, 168, 90), .12))
    DUST = np.c_[r.random(110) * W, r.random(110) * H, 8 + r.random(110) * 26, .8 + r.random(110) * 2.4, r.random(110) * 6.3]; YY, XX = np.mgrid[0:H, 0:W].astype(f32)
def put(im, p, y, a, x=0):
    if a <= .004: return
    h, w = p.shape[:2]; M = f32([[1, 0, x], [0, 1, y]]); al = cv2.warpAffine(p[..., 3], M, (W, H)) / 255 * a; rgb = cv2.warpAffine(p[..., 2::-1] * (p[..., 3:] / 255), M, (W, H)); sh = cv2.GaussianBlur(al, (0, 0), 14) * .55; im *= (1 - np.maximum(al, sh))[..., None]; im += rgb * a
def one(i):
    t = i / FPS; shot = 2 if CH else 0 if t < TB else 1 if t < L else 2; u = t - (0, TB, L)[shot]
    G = (110, 195, 255)
    if shot == 0: cx, cy, vw = 966, 1000, 1912 - 16 * u
    elif shot == 1: cx, cy, vw = 520 + 7 * u, 1190 - 8 * u, 1010 - 17 * u
    else: cx, cy, vw = 1452 - 2 * u, 1100 - 3 * u, 992 - 7 * u
    s = W / vw; ay = (1010, H / 2, 1010)[shot]; M = f32([[s, 0, W / 2 - cx * s], [0, s, ay - cy * s]]); s2 = s * .985; Mb = f32([[s2, 0, W / 2 - cx * s2 + (8 - 5 * u) * (shot > 0)], [0, s2, ay - cy * s2 - (FLOOR * (s - s2)) * -1]])
    fl = cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC; wp = lambda a, m: cv2.warpAffine(a, m, (W, H), flags=fl, borderMode=cv2.BORDER_REPLICATE)
    if shot == 0: on = .03 + .75 * ss((u - .1) / 1.6); wide = on
    elif shot == 1: on = .03 + .97 * ss((u - .15) / 1.0); wide = 0.
    else: on = 1. if u >= 0 else .10 + .20 * ss((u + L) / L); wide = ss(u / .22) * (1 + .5 * np.exp(-max(0, u) * 3))
    bg = np.clip(wp(BG, Mb), 0, 255); bg *= (.35 + .4 * on if shot < 2 else (.8 + .5 * min(1, wide)) * (.3 + .7 * ss(u / .22) if CH else 1))
    if shot: bg = cv2.GaussianBlur(bg, (0, 0), 5)
    im = bg; hz = np.zeros((H, W), f32)
    for j, v in enumerate(FOG): hz += cv2.warpAffine(v, f32([[1, 0, -500 + (22 + 14 * j) * t * (-1) ** j], [0, 1.25, 330]]), (W, H), borderMode=cv2.BORDER_REFLECT) / 3
    lamps = [[(40, 560, f32([120, 170, 255])), (W - 40, 560, f32([255, 150, 190]))], [(W * .16, 210, f32([120, 170, 255]))], [(30, 470, f32(G)), (W - 30, 470, f32(G)), (W / 2, 640, f32([70, 130, 190]))]][shot]
    glow = np.zeros((H, W, 3), f32)
    for lx, ly, c in lamps:
        r2 = (XX - lx) ** 2 + (YY - ly) ** 2; g = np.exp(-r2 / 420 ** 2) * .34 + np.exp(-r2 / 70 ** 2) * (.9 if shot != 1 and lx != W / 2 else 0); glow += g[..., None] * c
    im += glow * (hz * 1.15 + .15)[..., None] * (wide if shot != 1 else on * .8); im += (hz * np.exp(-((YY - (1270 if shot == 2 else 1300)) / 330) ** 2))[..., None] * f32([70, 42, 44]) * (.75 if shot == 2 else .5 * on)
    if shot == 0: put(im, TX["fin"], 372, ss((u - .5) / .6))
    if shot == 2: put(im, TX["cha"], 368, ss((u - .1) / .4))
    al = wp(AL, M); rgb = np.clip(wp(FG, M), 0, 255); lum = rgb.mean(2, keepdims=True); rgb = lum + (rgb - lum) * .88; rgb = 255 * (rgb / 255) ** 1.1
    if shot:                                                                                 # the light falls on this pair; the other side of the net stays dark
        side = ss(((1010 - (XX / s + cx - W / 2 / s)) * (0, 1, -1)[shot]) / 90 + .5); lit = on * ((.05 if shot == 1 else .1) + .9 * side)
    else: lit = np.full((H, W), 1.2 * (on if u < 0 else .15 + .85 * ss(u / .2)), f32)
    lit = lit * (1 - .42 * ss((YY - 1180) / 520) * (shot == 1)); rim = wp(RIM, M); rc = f32([120, 170, 255]) * (1 - ss((XX - 300) / 480))[..., None] + f32([255, 150, 200]) * ss((XX - 300) / 480)[..., None]; rc = f32(G) if shot == 2 else rc
    rgb = rgb * lit[..., None] + rim[..., None] * rc * (.55 if shot < 2 else .6) * (.35 + .65 * on); im = im * (1 - al[..., None]) + rgb * al[..., None]
    im += (hz * ss((YY - 1380) / 420))[..., None] * f32([64, 38, 40]) * (.35 * on)
    dl = np.zeros((H, W, 3), np.uint8)
    for x, y, v, r, ph in DUST:
        b = (.35 + .65 * np.sin(t * 1.1 + ph) ** 2) * (on if shot < 2 else 1.5); cv2.circle(dl, (int((x + 16 * np.sin(t * .5 + ph)) * 8), int(((y - v * t) % H) * 8)), int(r * 8), ((150 * b, 175 * b, 220 * b) if shot < 2 else (70 * b, 165 * b, 240 * b)), -1, cv2.LINE_AA, 3)
    im += cv2.GaussianBlur(dl, (0, 0), 1.4).astype(f32) * .5
    o = 1 - ss((u - (TB - .22)) / .2)
    if shot == 0: put(im, TX["ton"], 660, ss((u - .9) / .5)); im *= (1 - .75 * ss((YY - 1720) / 170))[..., None]
    else: im *= (1 - (.6, .72)[shot - 1] * ss((YY - 1180) / 330))[..., None]
    if shot == 1: put(im, TX["nam"], 1370, ss((u - .75) / .45) * o)
    if shot == 2: put(im, TX["nac"], 1330, ss((u - .7) / .45)); put(im, TX["beat"], 1545, ss((u - 1.3) / .45)); put(im, LOGO, 190, ss((u - 1.8) / .6), (W - 250) / 2)
    vg = 1 - .34 * (((XX - W / 2) / W) ** 2 + ((YY - 1000) / H) ** 2) * 2; im *= vg[..., None]; im += np.random.default_rng(i).normal(0, 3.2, (H // 2, W // 2, 1)).astype(f32).repeat(2, 0).repeat(2, 1)
    cut = min(1, u / .07 + .15) if shot and not CH else ss(t / .4); im *= cut * ss((DUR - t) / .5)
    cv2.imwrite(f"{OUT}/{i:04d}.jpg", np.clip(im, 0, 255).astype(np.uint8), [1, 95])
def mix(out):
    raw = f"{WK}/raw-pf.wav"; run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr
    run(["ffmpeg", "-y", "-ss", str(T0 - L), "-t", str(DUR), "-i", f"{WK}/../mus/76.mp3", "-af", f"afade=in:d=0.25,afade=out:st={DUR - 1.8:.2f}:d=1.8", "-ar", "48000", "-ac", "2", raw]); lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{OUT}/%04d.jpg", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out])
if __name__ == "__main__":
    if sys.argv[4] == "mix": mix(sys.argv[5]); sys.exit()
    os.makedirs(OUT, exist_ok=True); fr = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(N)
    with Pool(4, start) as p: list(p.imap_unordered(one, fr, chunksize=6 if len(sys.argv) <= 5 else 1))
