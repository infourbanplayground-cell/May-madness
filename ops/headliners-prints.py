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
print(len(ix), "prints")
