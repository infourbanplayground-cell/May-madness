# -*- coding: utf-8 -*-
"""IN THE MIRROR as an open-world game: our own game screen over the finished frames of heist-mirror3d.py (radar, wanted level in padel
balls, score, mission title, objectives, radio), police light in the mirror and on the car, and the music starting on the car radio.
  python3 ops/heist-mirror-game.py <work> <frames dir> <out.mp4>      after heist-mirror3d-finish.py (it reads its <frames>-fin and <frames>.wav)
No other game's logo, type, sound or screens. LEADER=153"""
import importlib.util, json, math, os, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("x", HERE + "/heist-mirror3d.py"); X = importlib.util.module_from_spec(sp); sp.loader.exec_module(X)
W, H, FPS, PASS, END, N = 1080, 1920, X.FPS, X.PASS, X.END, X.N; ss, cl = X.ss, X.cl; PTS = int(os.environ.get("LEADER", 153)); RADIO = PASS[1] - .6
CREAM, PINK, ORANGE, BALL = (246, 234, 211), (255, 45, 120), (255, 138, 40), (214, 240, 60)
WK, SRC, DST = sys.argv[1:4]; FONT = SRC.rstrip("/") + "-tex/archivo.ttf"; _f = {}
def F(sz, wd=76, wt=900):
    if (sz, wd, wt) not in _f: f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([wd if "idth" in str(a["name"]) else wt for a in f.get_variation_axes()]); _f[sz, wd, wt] = f
    return _f[sz, wd, wt]
def T(d, xy, s, sz, c, an="mm", wd=76, wt=900, st=5, a=1.): d.text(xy, s, font=F(sz, wd, wt), fill=(*c, int(255 * a)), anchor=an, stroke_width=st, stroke_fill=(8, 6, 14, int(255 * a)))
def ball(r, on, a=1.):
    q = r * 4; im = Image.new("RGBA", (q * 2 + 16,) * 2, (0, 0, 0, 0)); d = ImageDraw.Draw(im); b = (8, 8, 8 + 2 * q, 8 + 2 * q); d.ellipse((0, 0, 2 * q + 15, 2 * q + 15), fill=(8, 6, 14, 255)); d.ellipse(b, fill=(*(BALL if on else (58, 48, 70)), 255))
    m = Image.new("L", im.size, 0); e = ImageDraw.Draw(m); [e.arc((8 + s * q * 1.25 - 0, 8 - q * .1, 8 + s * q * 1.25 + 2 * q, 8 + 2.1 * q), 0, 360, 255, max(3, q // 7)) for s in (-1, 1)]; k = Image.new("L", im.size, 0); ImageDraw.Draw(k).ellipse(b, fill=255)
    im.paste(Image.new("RGBA", im.size, (255, 255, 255, 255) if on else (96, 84, 112, 255)), (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(k)))); im = im.resize((r * 2 + 4,) * 2, Image.LANCZOS)
    if a < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im
def road(s): return 26 * math.sin(s / 95) + 13 * math.sin(s / 41 + 1)                    # the radar's coast road, by metres driven
def radar(t):
    R, K = 122, 3; n = 2 * R * K; im = Image.new("RGB", (n, n), (42, 24, 62)); d = ImageDraw.Draw(im); s0 = X.dist(t); z = 1.55 * K; cx, cy = n / 2, n * .42; pt = lambda x, m: (cx + (x - road(s0)) * z, cy - (m - s0) * z)
    sea = [pt(road(s0 + m) - 34, s0 + m) for m in range(-110, 111, 6)]; d.polygon([(0, n), *sea, (0, 0)], fill=(26, 58, 92))
    for k in range(int((s0 - 120) // 46), int((s0 + 120) // 46) + 1): m = k * 46; d.line([pt(road(m), m), pt(road(m) + 260, m + 22)], fill=(98, 74, 122), width=5 * K)
    for o in (44, 88): d.line([pt(road(s0 + m) + o, s0 + m) for m in range(-110, 111, 6)], fill=(98, 74, 122), width=4 * K)
    L = [pt(road(s0 + m), s0 + m) for m in range(-110, 111, 4)]; d.line(L, fill=(255, 138, 40), width=10 * K, joint="curve"); d.line(L, fill=(255, 190, 90), width=5 * K, joint="curve")
    for k in range(3):
        b = X.back(k, t)
        if b < 95:
            x, y = pt(road(s0 - b * 1.25 - 8) + (-7, 7, 0)[k], s0 - b * 1.25 - 8); c = (60, 130, 255) if int(t * 5 + k) % 2 else (255, 40, 60); r = 9 * K; d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=(255, 255, 255), width=2 * K)
    a = math.atan2(road(s0 + 8) - road(s0 - 2), 10); P = [(0, -16), (11, 12), (0, 6), (-11, 12)]; d.polygon([(cx + K * (x * math.cos(a) - y * math.sin(a)), cy + K * (x * math.sin(a) + y * math.cos(a))) for x, y in P], fill=(255, 255, 255), outline=(8, 6, 14))
    im = im.resize((2 * R, 2 * R), Image.LANCZOS); o = Image.new("RGBA", (2 * R + 16,) * 2, (0, 0, 0, 0)); m = Image.new("L", (n, n), 0); ImageDraw.Draw(m).ellipse((0, 0, n, n), fill=255); g = Image.new("L", (n, n), 0); ImageDraw.Draw(g).ellipse((0, 0, n, n), fill=255)
    rim = Image.new("RGBA", (n, n), (8, 6, 14, 255)); o.paste(rim.resize(o.size), (0, 0), g.resize(o.size, Image.LANCZOS)); o.paste(im, (8, 8), m.resize((2 * R, 2 * R), Image.LANCZOS)); return o
SAY = [(1.75, 4.1, [("Stay ahead of the ", CREAM), ("chasers", PINK), (".", CREAM)]), (7.75, 10.0, [("Two on you. ", PINK), ("Two more coming.", CREAM)]), (14.25, 15.6, [("Protect ", CREAM), ("first place", ORANGE), (".", CREAM)])]
def wanted(t): return sum(t >= p for p in (PASS[0], PASS[1], PASS[2], PASS[3], 13.0))
def hud(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); a = ss((t - 1.35) / .3) * (1 - ss((t - END + .35) / .25))
    if a > 0:
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(o); o.alpha_composite(radar(t), (44, 656)); n = wanted(t); last = max([p for p in (*PASS[:4], 13.0) if p <= t], default=-9); u = t - last
        e.rounded_rectangle((752, 752, 1046, 910), 24, fill=(12, 8, 22, 175))
        for k in range(5): on = k < n and not (n == 5 and int(t * 6) % 2); r = 19 + (int(10 * (1 - ss(u / .35))) if k == n - 1 and u < .35 else 0); b = ball(r, on); o.alpha_composite(b, (1028 - 21 - k * 46 - b.width // 2, 786 - b.height // 2))
        T(e, (1028, 837), f"HASSAN {PTS}", 48, CREAM, "rm"); g = X.GAP; lead = f"LEAD {min(g.values())}"; T(e, (1028, 882), lead, 36, PINK if t > PASS[1] and int(t * 4) % 2 and t < PASS[1] + 1.5 else ORANGE, "rm")
        o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(o)
    for t0, t1, parts in SAY:
        q = ss((t - t0) / .2) * (1 - ss((t - t1) / .2))
        if q > 0:
            w = sum(F(50, 88, 800).getlength(s) for s, _ in parts); x = (W - w) / 2; assert w < 940, parts
            for s, c in parts: T(d, (x, 1096), s, 50, c, "lm", 88, 800, 5, q); x += F(50, 88, 800).getlength(s)
    q = ss((t - RADIO) / .18) * (1 - ss((t - RADIO - 2.2) / .3))
    if q > 0:
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(o); y = 1080; T(e, (W / 2, y), "URBAN PLAYGROUND FM", 56, CREAM, wd=88); e.line((250, y + 52, 830, y + 52), fill=(8, 6, 14, 255), width=12); e.line((254, y + 52, 826, y + 52), fill=(*CREAM, 255), width=4); x = 254 + 572 * (.2 + .5 * ss((t - RADIO) / .55))
        [e.line((254 + k * 57.2, y + 43, 254 + k * 57.2, y + 52), fill=(*CREAM, 255), width=4) for k in range(11)]; e.line((x, y + 32, x, y + 66), fill=(*PINK, 255), width=9); o.putalpha(o.getchannel("A").point(lambda v: int(v * q))); im.alpha_composite(o)
    q = ss((t - .12) / .2) * (1 - ss((t - 1.35) / .22))
    if q > 0:
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(o); z = ss((t - .12) / .5); T(e, (W / 2, 800), "MISSION 08", 74, ORANGE, wd=100, wt=800); T(e, (W / 2, 936), "NO WAY BACK", 160, CREAM, wd=70, st=8); k = 330 * z; e.rectangle((W / 2 - k, 1046, W / 2 + k, 1054), fill=(*PINK, 255)); T(e, (W / 2, 1106), "Al Hail North, tonight", 48, CREAM, wd=90, wt=700); o.putalpha(o.getchannel("A").point(lambda v: int(v * q))); im.alpha_composite(o)
    return im
def lamps(i):
    a = cv2.imread(f"{SRC}/{i:04d}.png").min(2); h, w = a.shape; b = int(h * .55); ys, xs = np.where(a[b:] > 250)
    return [np.median(xs) * W / w, (np.median(ys) + b) * H / h, len(xs)] if len(xs) > 40 else [np.nan] * 3
def one(i):
    t = i / FPS + 1e-4; im = cv2.imread(f"{SRC.rstrip('/')}-fin/{i:04d}.jpg").astype(np.float32) / 255; near = ss((t - PASS[0]) / 1.2) * (.45 + .55 * ss((t - PASS[1]) / (PASS[4] - PASS[1]))) * (1 - .55 * ss((t - END) / .8)) * (1 - ss((t - X.DUR + .5) / .5))
    im *= 1 - .82 * (1 - ss((t - 1.35) / .3))
    if near > 0:                                                                                                      # two flashes red, two flashes blue
        f = t * 2.2 % 1; k = lambda c: max(0, 1 - abs(((f - c + .5) % 1) - .5) / .075); R, B = max(k(.12), k(.30)), max(k(.62), k(.80)); x, y, _ = LAMP[i]; r = 70 + 120 * near
        for v, c, dx in ((R, (.16, .06, 1.), -1), (B, (1., .34, .10), 1)):
            if v <= 0: continue
            col = np.float32(c)[None, None]; X0 = x + dx * r * .55; g = np.exp(-(((XX - X0) / r) ** 2 + ((YY - y + r * .42) / (r * .5)) ** 2)) * 1.25 + np.exp(-(((XX - X0) / (r * .16)) ** 2 + ((YY - y + r * .42) / (r * .10)) ** 2)) * 1.6
            wash = np.clip((YY - 900) / 500, 0, 1) * (.35 + .65 * np.exp(-((XX - (0 if dx < 0 else W)) / 620) ** 2)); im += (cv2.resize(g, (W, H))[..., None] * near + cv2.resize(wash, (W, H))[..., None] * near * .26) * v * col
    im = np.clip(im, 0, 1); h = np.asarray(hud(t)).astype(np.float32) / 255; A = h[..., 3:]; im = im * (1 - A) + h[..., 2::-1] * A; cv2.imwrite(f"{TMP}/{i:04d}.jpg", (im * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
def sound(out):
    SIR = os.environ.get("SIREN", "1641"); e = f"if(lt(t,{PASS[0]}),0,min(1,(t-{PASS[0]})/9))"                      # the radio is small until the station changes
    g = (f"[0:a]asplit=2[a][b];[a]highpass=f=320,lowpass=f=2300,volume=.75,volume='1-min(1,max(0,(t-{RADIO + .3})/.12))':eval=frame[r];[b]volume='min(1,max(0,(t-{RADIO + .3})/.12))':eval=frame[m];"
         f"[1:a]aformat=channel_layouts=stereo,lowpass=f=2600,aecho=.6:.5:60|110:.3|.2,volume='.16*{e}*(1-.7*min(1,max(0,(t-{END})/1)))':eval=frame[s];[2:a]adelay={int(RADIO * 1000)}:all=1,volume=.0[q];[r][m][s][q]amix=inputs=4:normalize=0:duration=first,alimiter=limit=0.84:level=false")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC.rstrip("/") + ".wav", "-stream_loop", "-1", "-i", f"{WK}/sfx/{SIR}.mp3", "-i", f"{WK}/sfx/166.mp3", "-filter_complex", g, "-ar", "48000", "-t", f"{N / FPS}", out], check=True)
if __name__ == "__main__":
    cv2.setNumThreads(1); TMP = SRC.rstrip("/") + "-game"; os.makedirs(TMP, exist_ok=True); YY, XX = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    if len(sys.argv) > 4: LAMP = {int(i): lamps(int(i)) for i in sys.argv[4].split(",")}; LAMP = {i: v if v[0] == v[0] else [650, 1475, 0] for i, v in LAMP.items()}; [one(i) for i in LAMP]; sys.exit()
    with Pool(4) as ex: A = np.array(ex.map(lamps, range(N)))
    ok = np.where(~np.isnan(A[:, 0]))[0]; LAMP = np.stack([np.convolve(np.pad(np.interp(range(N), ok, A[ok, c]), 4, "edge"), np.ones(9) / 9, "valid") for c in range(3)], 1)
    with Pool(4) as ex: ex.map(one, range(N), chunksize=6)
    wav = SRC.rstrip("/") + "-game.wav"; sound(wav)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", TMP + "/%04d.jpg", "-i", wav, "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", DST], check=True); print(DST)
