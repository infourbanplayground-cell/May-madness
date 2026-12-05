"""Cut players out of their Heist portraits (transparent PNGs) with ISNet.

Model: rembg's isnet-general-use.onnx (github.com/danielgatis/rembg releases,
v0.0.0), run with onnxruntime — python3.13 here has onnxruntime, numpy, PIL.

  python3.13 ops/heist-cutouts.py <model.onnx> <portraits dir> <out dir> <id> [<id> ...]
"""
import os
import sys

import numpy as np
import onnxruntime as ort
from PIL import Image

M, src, out, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
os.makedirs(out, exist_ok=True)
sess = ort.InferenceSession(M, providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0].name
for pid in ids:
    im = Image.open(os.path.join(src, pid + ".jpg")).convert("RGB")
    x = np.asarray(im.resize((1024, 1024), Image.BILINEAR), dtype=np.float32) / 255.0 - 0.5
    m = sess.run(None, {inp: x.transpose(2, 0, 1)[None]})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-8)
    rgba = im.copy()
    rgba.putalpha(Image.fromarray((m * 255).astype("uint8")).resize(im.size, Image.LANCZOS))
    rgba.save(os.path.join(out, pid + ".png"))
    print(pid, flush=True)
