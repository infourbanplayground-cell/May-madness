#!/usr/bin/env python3
"""EP.09, LIGHTS ON, the short cut: version 2's pictures (ops/heist-turn.py) at Mixkit 76's speed, a lamp on every bar, 24 s instead of 34.
python3 ops/heist-lights-short.py <work> <out dir> [n,n] ; ... mix out.mp4"""
import os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); s = open(D_ + "/heist-turn.py").read(); m_ = s.index('if __name__ == "__main__":')
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('NB = 54; END = 34.1; NF = int(END * FPS)', 'BT = 60 / 103.5; B = lambda b: b * BT; NB = 42; END = B(35) + 4.6; NF = int(END * FPS)')
sub('[("roof", 0, 6), (0, 6, 11), (1, 11, 16), (2, 16, 21), (3, 21, 26), ("aamir", 26, 32), ("won", 32, 36), ("out0", 36, 37), ("out1", 37, 38), ("out2", 38, 39), ("out3", 39, 40), ("outA", 40, 41), ("last", 41, NB)]',
    '[("roof", 0, 3), (0, 3, 7), (1, 7, 11), (2, 11, 15), (3, 15, 19), ("aamir", 19, 24), ("won", 24, 27), ("out0", 27, 28), ("out1", 28, 29), ("out2", 29, 30), ("out3", 30, 31), ("outA", 31, 32), ("last", 32, NB)]')
sub('L = 2 * BT', 'L = BT', 2); sub('L + .30, D, 0', 'L + .12, D, 0', 2); sub('("roof", .7, D, 0)', '("roof", .25, D, 0)'); sub('L = 5 * BT', 'L = 3 * BT'); sub('x = 5 * BT + .35', 'x = 3 * BT + .30'); sub('("last", .55, L - .05, 0)', '("last", .30, L - .05, 0)')
# the lamp comes on and the camera leans in with it: one soft push, not a jump
sub('1.015 + .055 * e, cx', '1.015 + .045 * e + (.05 * (1 - np.exp(-on * 5)) if on and on > 0 and D < 4 * BT + .01 else .05 if D > 4 * BT + .01 else 0), cx'); sub('z = 1.02 + .05 * u / D', 'z = 1.02 + .04 * u / D + .05 * (1 - np.exp(-max(0, u - L) * 5))'); sub('o = cam(o, 1.05 + .01 * u / D, 525, 990)', 'o = cam(o, 1.10 + .01 * u / D, 525, 990)')
sub('n("ONE STAYS ON.", 170, 400)])', 'n("ONE STAYS ON.", 170, 400)]); T["e2"] = words([n("LAST NIGHT  ·  DOUBLE POINTS", 46, 617, f="w", tr=.05), n("TONIGHT  ·  5:30 PM", 62, 695, GOLD, "w", .05)])')
def mix(out):
    """Mixkit 76, 103.5 a minute: drums on the first lamp, the big bars on Aamir's, a step down with each lamp that goes out, near silence, then everything back."""
    SR = 48000; ld = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-af", f"aresample={SR}", "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).astype(np.float64); N = int(END * SR); t = np.arange(N) / SR; mu = ld(f"{WK}/../mus/76.mp3"); x = np.zeros((N, 2)); G0 = 20.62
    def seg(t0, t1, m0, g=1., fi=.02, fo=.02): a, e = int(t0 * SR), min(N, int(t1 * SR)); q = mu[int(m0 * SR):][:e - a].copy(); n = len(q); w = np.ones(n); i, o = int(fi * SR), int(fo * SR); w[:i] *= np.linspace(0, 1, i); w[-o:] *= np.linspace(1, 0, o); x[a:a + n] += q * w[:, None] * g
    seg(0, B(4), G0 - B(4), 1., .25); seg(B(4), B(20), G0); seg(B(20), B(35), G0 + B(40)); seg(B(35), END, 91.43 if os.environ.get("HIT") else G0 + B(56))
    d = np.ones(N)
    for k, v in enumerate((.70, .48, .30, .17, .05)): h = ss((t - B(27 + k) - .28) / .12); d = d * (1 - h) + v * h
    h = ss((t - B(35) + .02) / .02); x *= ((d * (1 - h) + h) * (1 - ss((t - END + 1.0) / .95)))[:, None]
    raw = f"{WK}/raw-short.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu, [round(20 * np.log10(np.sqrt((x[int(B(a) * SR):int(B(a + 4) * SR)] ** 2).mean()) + 1e-9), 1) for a in range(0, 40, 4)])
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{DST}/%04d.jpg", "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "10M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out])
sub('exec(open(R + "ops/heist_turn_mix.py").read()); ', ''); _f = __file__; __file__ = D_ + "/heist-turn.py"
exec(s)
