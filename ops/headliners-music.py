#!/usr/bin/env python3
"""HEADLINERS: one real, licensed track per night, and the video the owner picks them from.
python3 ops/headliners-music.py <work dir> [out.mp4]
Incompetech = Kevin MacLeod, CC BY 4.0: the credit line MUST be in the caption of anything that uses it (CREDITS.txt). Mixkit = free licence, no credit. No track is in git."""
import concurrent.futures as cf, json, os, subprocess, sys, urllib.parse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = sys.argv[1]; os.makedirs(W, exist_ok=True); SR = 44100
INC = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/"; MIX = "https://assets.mixkit.co/music/%s/%s.mp3"
TRACKS = {1: ("i", "Chipper"), 2: ("i", "Disco con Tutti"), 3: ("m", "403", "G Eazy NBA type, Arulo"), 4: ("i", "Ibn Al-Noor"), 5: ("m", "745", "House Vibez, Lily J"), 6: ("i", "Deuces"), 7: ("i", "Newer Wave"), 8: ("i", "Funky Chunk"), 9: ("i", "Highlight Reel"), 10: ("i", "Full On")}
G = {g["night"]: g for g in json.load(open(R + "/headliners-season.json"))["genres"]}
def get(n):
    t = TRACKS[n]; p = f"{W}/n{n}.mp3"; u = INC + urllib.parse.quote(t[1]) + ".mp3" if t[0] == "i" else MIX % (t[1], t[1])
    if not os.path.exists(p): subprocess.run(["curl", "-sf", "-m", "60", "-o", p, u], check=True)
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], stdout=-1, check=True).stdout, np.float32).reshape(-1, 2)
    return n, x
def best(x, sec):
    """the fullest stretch: loud, and with an onset right at its start"""
    h = SR // 20; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h * 2) ** 2).mean(1)); k = int(sec * 20); c = np.convolve(e, np.ones(k), "valid"); d = np.diff(e, prepend=e[0])[:len(c)]; ok = c > c.max() * .93; i = int(np.argmax(np.where(ok, d, -9))); return max(0, i * h - SR // 50)
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(5) as p: X = dict(p.map(get, TRACKS))
    CUT = 8; at = {n: best(x, CUT) for n, x in X.items()}; json.dump({n: round(a / SR, 3) for n, a in at.items()} | {1: 43.34}, open(W + "/best.json", "w")); f = np.minimum(1, np.minimum(np.arange(CUT * SR) / (SR * .02), (CUT * SR - np.arange(CUT * SR)) / (SR * .25)))[:, None]; out = []
    for n in TRACKS: s = X[n][at[n]:at[n] + CUT * SR]; s = s / (np.sqrt((s ** 2).mean()) + 1e-6) * .13; out.append(np.tanh(s * f)); print(n, G[n]["genre"], TRACKS[n][1:], f"{len(X[n]) / SR:.0f}s, from {at[n] / SR:.1f}s")
    if len(sys.argv) > 2:
        F = lambda z: ImageFont.truetype(W + "/../g8/w.ttf", z)
        for n in TRACKS:
            im = Image.new("RGB", (720, 720), (18, 16, 15)); d = ImageDraw.Draw(im); d.text((360, 150), f"NIGHT {n}", font=F(40), fill=(240, 160, 60), anchor="mm"); z = 96
            while d.textlength(G[n]["genre"].upper(), font=F(z)) > 640: z -= 4
            d.text((360, 290), G[n]["genre"].upper(), font=F(z), fill=(250, 240, 220), anchor="mm"); d.text((360, 420), TRACKS[n][-1], font=F(30), fill=(200, 190, 175), anchor="mm"); d.text((360, 620), "PRIVATE. DO NOT POST", font=F(24), fill=(150, 120, 100), anchor="mm"); im.save(f"{W}/c{n:02d}.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", f"1/{CUT}", "-i", W + "/c%02d.png", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-r", "10", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", sys.argv[2]], input=np.concatenate(out).astype(np.float32).tobytes(), check=True)
