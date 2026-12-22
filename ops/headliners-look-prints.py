"""HEADLINERS: every player printed the way ONE NIGHT prints, for its posts.

  python3.13 ops/headliners-look-prints.py 1     -> brand/headliners/looks/n1/p/<id>.webp

Opaque inside the outline (two players can stand in front of each other), clear outside.
Not in git (10MB a night): the server keeps them with the look, and this rebuilds them.
The cut-outs are cached in <scratch>/hl/cut, so the next night's prints take seconds.
"""
import importlib.util, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n = int(sys.argv[1])
s = importlib.util.spec_from_file_location("c", os.path.join(H, "ops", "mock-headliners-covers.py")); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
SRC, CUT = os.path.join(c.SP, "portraits"), os.path.join(c.SP, "hl", "cut"); OUT = os.path.join(H, "brand", "headliners", "looks", f"n{n}", "p")
PRINT = {1: lambda im: c.halftone(im, 7, "#0C0B0A", 32, .72, "#E9E3D2")}[n]
def one(f):
    im = Image.open(os.path.join(CUT, f)); PRINT(im).save(os.path.join(OUT, f[:-4] + ".webp"), quality=62, method=4); return f
if __name__ == "__main__":
    os.makedirs(CUT, exist_ok=True); os.makedirs(OUT, exist_ok=True)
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
