"""HEADLINERS: every player as a one-ink print, for the poster on their phone.

Each portrait is cut out (ISNet, as ops/heist-cutouts.py), its painted name banner
is trimmed, and it is printed as a black halftone on nothing, so the page can put
any ground behind it. Only new or changed portraits are done again.

  python3.13 ops/headliners-prints.py [portraits dir]   -> brand/headliners/prints/<id>.webp + index.json
"""
import hashlib, importlib.util, json, os, sys
import numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = importlib.util.spec_from_file_location("c", os.path.join(H, "ops", "mock-headliners-covers.py")); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(c.SP, "portraits"); OUT = os.path.join(H, "brand", "headliners", "prints"); os.makedirs(OUT, exist_ok=True)
IX = os.path.join(OUT, "index.json"); ix = json.load(open(IX)) if os.path.exists(IX) else {}
sess = ort.InferenceSession(os.path.join(c.SP, "models", "isnet-general-use.onnx"), providers=["CPUExecutionProvider"]); inp = sess.get_inputs()[0].name
for f in sorted(os.listdir(SRC)):
    if not f.endswith(".jpg"): continue
    pid, raw = f[:-4], open(os.path.join(SRC, f), "rb").read(); v = hashlib.sha256(raw).hexdigest()[:8]
    if ix.get(pid) == v and os.path.exists(os.path.join(OUT, pid + ".webp")): continue
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    x = np.asarray(im.resize((1024, 1024), Image.BILINEAR), dtype=np.float32) / 255 - .5
    m = sess.run(None, {inp: x.transpose(2, 0, 1)[None]})[0][0, 0]; m = (m - m.min()) / (m.max() - m.min() + 1e-8)
    al = Image.fromarray((m * 255).astype("uint8")).resize(im.size, Image.LANCZOS).point(lambda q: 0 if q < 60 else min(255, int((q - 60) * 1.4))).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1))
    im = im.convert("RGBA"); im.putalpha(al); im = im.crop((0, 0, im.width, int(im.height * .82))); im = im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS)
    c.halftone(im, 7, "#0B0B0C", 30, .8).save(os.path.join(OUT, pid + ".webp"), quality=70, method=5)
    ix[pid] = v; json.dump(ix, open(IX, "w")); print(pid, flush=True)
# HEADS: the same print cropped to the head, 240px, for the courts on the big screen.
# heads.json holds [centre x, centre y, head height] on the 1000px print. The 83 of
# 22 Dec were found from the outline and fifteen corrected by eye; a NEW player is
# found the same way here, so look at them once before their night.
from PIL import ImageDraw
HJ = os.path.join(H, "brand", "headliners", "heads.json"); hd = json.load(open(HJ)); os.makedirs(os.path.join(OUT, "h"), exist_ok=True)
def find(im):
    a = np.asarray(im.getchannel("A").filter(ImageFilter.GaussianBlur(9)).resize((250, round(im.height / 4)))) > 40; rows = []
    for y in range(a.shape[0]):
        xs = np.flatnonzero(a[y])
        if len(xs) < 8: rows.append(None); continue
        q = max(np.split(xs, np.flatnonzero(np.diff(xs) > 6) + 1), key=lambda q: len(q) - abs(q.mean() - 125) * .6); rows.append((q[0], q[-1]))
    y0 = next(y for y in range(len(rows) - 6) if all(r and abs((r[0] + r[1]) / 2 - 125) < 75 and r[1] - r[0] > 14 for r in rows[y:y + 6]))
    w = np.convolve([(r[1] - r[0]) if r else 0 for r in rows[y0:y0 + 110]], np.ones(5) / 5, "same"); hw = min(max(w[8:32].max(), 38), 78); r = rows[y0 + 16]
    return [round((r[0] + r[1]) * 2), round((y0 + hw * .68) * 4), round(hw * 1.36 * 4)]
for pid in ix:
    im = Image.open(os.path.join(OUT, pid + ".webp")).convert("RGBA")
    if pid not in hd: hd[pid] = find(im); print("new head, check it:", pid)
    cx, cy, hh = hd[pid]; k = hh * 1.5
    im.crop((int(cx - k / 2), int(cy - k * .52), int(cx + k / 2), int(cy + k * .48))).resize((240, 240), Image.LANCZOS).save(os.path.join(OUT, "h", pid + ".webp"), quality=80, method=5)
json.dump(hd, open(HJ, "w"))
# REACH: how far a player's picture goes left and right of the head, at head height, in heads. A racket held up beside
# the face must never cover a partner's: whoever reaches further towards the other stands behind (hlReach in the screens).
rc = {}
for pid in ix:
    a = np.asarray(Image.open(os.path.join(OUT, pid + ".webp")).convert("RGBA").getchannel("A").filter(ImageFilter.GaussianBlur(6))) > 40; cx, cy, hh = hd[pid]; b = a[max(0, int(cy - hh * .5)):int(cy + hh * .42)]; xs = np.flatnonzero(b.sum(0) > hh * .12)
    rc[pid] = [round(float(cx - xs[0]) / hh, 2), round(float(xs[-1] - cx) / hh, 2)]
json.dump(rc, open(os.path.join(H, "brand", "headliners", "reach.json"), "w"))
print(len(ix), "prints and heads")
