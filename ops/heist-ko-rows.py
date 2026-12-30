#!/usr/bin/env python3
"""EP.09's semi-finals (one film each) and final, in the look of ops/heist-qf-rows.py: one match fills the screen, two doors burst, the pairs lean out, then it steps back under the logo with what it is for. About 9 s.
python3 ops/heist-ko-rows.py <work> <state.json> <boxes 3D dir> semi1|semi2|final <out.mp4> [n,n = stills]     SAMPLE=1 = the first two quarter-finals as a stand-in, marked SAMPLE.   Music (credit in the caption): Kevin MacLeod, CC BY 4.0"""
import os, sys
R0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; WK9, ST9, B39, KN, OUT9 = sys.argv[1:6]; ST_ILL = sys.argv[6:7]; SMPL = bool(os.environ.get("SAMPLE"))
src = open(R0 + "ops/heist-qf-rows.py").read().split("def one(i):")[0]
def sub(a, b): global src; assert src.count(a) >= 1, a; src = src.replace(a, b)
sub('os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"', "R0"); sub('B3_, "qf", OUT]', 'B3_, "qf" if SMPL else KN, OUT]')
NAME_ = {"semi1": "SEMI-FINAL 1", "semi2": "SEMI-FINAL 2", "final": "THE FINAL"}[KN]; FOR_ = "LAST TWO BOXES. ONE TAKES THE NIGHT." if KN == "final" else "WINNER PLAYS THE FINAL."
sub('f"QUARTER-FINAL {k + 1}"', "NAME_"); sub("8 PAIRS. 4 GO THROUGH.", '" + FOR_ + "'); sub("f-qfrows", "f-ko-{KN}")
sub("WL = w[:2400, :1720] * 1.25", "WL = np.tile(w, (2, 1, 1))[:3500, :2430] * 1.25"); sub("SH(-320, -240)", "SH(-675, -700)"); sub("hom(yaw, pit, z, dx, 0, zm)", "hom(yaw, pit, z, dx, DY, zm * ZM)"); ZM, DY = 1., 0.
sys.argv = ["x", WK9, ST9, B39, OUT9] + ST_ILL; exec(compile(src, "qfrows", "exec")); SETS = SETS[:1]; COLS = COLS[:2]
KIND = KN; B3 = B39; _b = {"semi1": .5, "semi2": .5, "final": .5}[KN]
exec(open(R0 + "ops/heist_ko_beats.py").read())      # BT, M0, HIT, BACK, END: read off the two tracks
N = int(END * FPS); T0 = 0.
MUS[KN] = (TRACK, M0, 1)
def one(i):
    global ZM, DY
    t = i / FPS; u = t / BT; e = s5((u - BACK) / 1.5); out = []; mv = u > BACK and e < .995
    for q in range(5 if mv else 3 if u < 1 else 1):
        v = u + (q / 5 * .6 / FPS / BT if mv or u < 1 else 0); w = s5((v - BACK) / 1.5); ZM = 1 - .33 * w; DY = -34 * w; out.append(scene(0, v))
    o = sum(out) / len(out)
    for at in HIT:
        z = (u - at + .05) * BT
        if 0 <= z < .5: k = 10 * math.exp(-z * 11); o = cv2.warpAffine(o, f32([[1.012, 0, -6 + k * math.sin(z * 60)], [0, 1.012, -11 + k * math.cos(z * 52)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    a = ss((u - BACK - .7) / .4); o = put(o, LOGOS, a); o = put(o, E2, ss((u - BACK - 1.0) / .4))
    if SMPL: o = put(o, SMP, 1)
    o = o * ss(t / .25) * (1 - ss((t - END + .35) / .3)); o = np.clip(o * VIG + GR[i % 7] * float(o.mean() > .004), 0, 1); cv2.imwrite(f"{FD}/{i:04d}.jpg", (o * 255).astype(np.uint8), [1, 95])
if __name__ == "__main__":
    os.makedirs(FD, exist_ok=True); print([[label(t) for t in s] for s in SETS])
    if not ONLY_: [os.remove(f"{FD}/{f}") for f in os.listdir(FD)]
    with Pool(4, start) as p: list(p.imap_unordered(one, ONLY_ or range(N), chunksize=1 if ONLY_ else 5))
    if not ONLY_: mix()
