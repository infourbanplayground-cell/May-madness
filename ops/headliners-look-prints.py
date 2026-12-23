"""HEADLINERS: every player printed the way ONE NIGHT prints, for its posts.

  python3.13 ops/headliners-look-prints.py 1     -> brand/headliners/looks/n1/p/<id>.webp

Opaque inside the outline (two players can stand in front of each other), clear outside.
Not in git (10MB a night): the server keeps them with the look, and this rebuilds them.
The cut-outs are cached in <scratch>/hl/cut, so the next night's prints take seconds.
"""
import importlib.util, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n = int(sys.argv[1])
s = importlib.util.spec_from_file_location("c", os.path.join(H, "ops", "mock-headliners-covers.py")); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
SRC, CUT = os.path.join(c.SP, "portraits"), os.path.join(c.SP, "hl", "cut"); OUT = os.path.join(H, "brand", "headliners", "looks", f"n{n}", "p")
def mag(im):
    """a black and white magazine photograph: the person's own tones, a little more contrast, warm paper"""
    a = np.asarray(im).astype(np.float32); G = a[..., 0] * .34 + a[..., 1] * .5 + a[..., 2] * .16; m = a[..., 3] > 128; p, z = np.percentile(G[m], (1, 99.3)); G = np.clip((G - p) / (z - p), 0, 1); G = G * .55 + G * G * (3 - 2 * G) * .45
    a[..., :3] = np.array([20, 18, 18.]) + G[..., None] * (np.array([255, 247, 234.]) - 20); return Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")
def tone(im, inks):
    """the same photograph in two inks: night 5 deep blue on cream, night 6 the brown and gold of an old record sleeve"""
    a = np.asarray(mag(im)).astype(np.float32).copy(); g = ((a[..., :1] - 20) / 235).clip(0, 1); d, l = (np.array(v, np.float32) for v in inks); a[..., :3] = d + (l - d) * g; return Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")
PRINT = {1: lambda im: c.halftone(im, 7, "#0C0B0A", 32, .72, "#E9E3D2"), 2: lambda im: c.steps(im, ["#3B0D1A", "#8C1838", "#E0482A", "#FFB23E", "#FFE9C2"], .85), 3: mag, 4: lambda im: im, 5: lambda im: tone(im, ((13, 20, 78), (255, 243, 228))), 6: lambda im: tone(im, ((26, 18, 10), (255, 236, 196))), 10: lambda im: tone(im, ((32, 10, 44), (255, 240, 218)))}[n]
HEADS = json.load(open(os.path.join(H, "brand", "headliners", "heads.json")))
def one(f):
    im = Image.open(os.path.join(CUT, f)); q = PRINT(im); q.save(os.path.join(OUT, f[:-4] + ".webp"), quality=62, method=4)
    if n > 1:      # the head on its own for the courts (night 1 uses the season's black ones), its shoulders fading out
        cx, cy, hh = HEADS[f[:-4]]; k = hh * 1.42; q = q.crop((int(cx - k / 2), int(cy - k * .52), int(cx + k / 2), int(cy + k * .48))).resize((240, 240), Image.LANCZOS); a = np.asarray(q).astype(np.float32).copy(); y, x = np.mgrid[:240, :240] / 239
        a[..., 3] *= np.clip((1 - y) / .1, 0, 1) * np.clip(x / .07, 0, 1) * np.clip((1 - x) / .07, 0, 1); Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA").save(os.path.join(OUT, "..", "h", f[:-4] + ".webp"), quality=80, method=4)
    return f
if __name__ == "__main__":
    os.makedirs(CUT, exist_ok=True); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(OUT, "..", "h"), exist_ok=True) if n > 1 else None
    todo = [f[:-4] for f in sorted(os.listdir(SRC)) if f.endswith(".jpg") and not os.path.exists(os.path.join(CUT, f[:-4] + ".png"))]
    if todo:
        import onnxruntime as ort
        ses = ort.InferenceSession(os.path.join(c.SP, "models", "isnet-general-use.onnx"), providers=["CPUExecutionProvider"]); inp = ses.get_inputs()[0].name
        for pid in todo:     # the same cut and crop as headliners-prints.py, so heads.json fits these too
            im = Image.open(os.path.join(SRC, pid + ".jpg")).convert("RGB"); x = np.asarray(im.resize((1024, 1024), Image.BILINEAR), dtype=np.float32) / 255 - .5
            m = ses.run(None, {inp: x.transpose(2, 0, 1)[None]})[0][0, 0]; m = (m - m.min()) / (m.max() - m.min() + 1e-8)
            al = Image.fromarray((m * 255).astype("uint8")).resize(im.size, Image.LANCZOS).point(lambda q: 0 if q < 60 else min(255, int((q - 60) * 1.4))).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1))
            im = im.convert("RGBA"); im.putalpha(al); im = im.crop((0, 0, im.width, int(im.height * .82))); im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS).save(os.path.join(CUT, pid + ".png")); print(pid, flush=True)
    with ProcessPoolExecutor(4) as ex: print(len(list(ex.map(one, sorted(os.listdir(CUT))))), "prints for night", n)
