# -*- coding: utf-8 -*-
"""Every player picture on HEADLINERS as printed dots (owner, 2 Jan 2027: "everybody is complaining that their pics are AI generated").
  python3.13 ops/headliners-dots.py <cut-outs dir> <out dir> [<small real photos dir> <isnet.onnx>]
Cut-outs are ops/heist-cutouts.py's (the FULL portraits). Upload the out dir over /var/www/headliners.urbanpadel.om/public/studio. A new portrait: run this, not the plain
studio crop. Tones are never stretched to white, so everybody keeps their own skin tone."""
import json, os, sys
import cv2, numpy as np
from PIL import Image
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); hd = json.load(open(H + "/brand/headliners/heads.json")); W, HT = 864, 1080
PAPER, INK = (241, 99, 45), (20, 17, 15)
def dots(rgb, a, pitch=9.6, ss=2):
    g = np.asarray(rgb.convert("L"), np.float32) / 255; g = g + .8 * (g - cv2.GaussianBlur(g, (0, 0), 20)) + .9 * (g - cv2.GaussianBlur(g, (0, 0), 4.2)); g = np.clip((g - .05) * 1.3, 0, 1); m = np.asarray(a, np.float32) / 255; g = 1 - (1 - g) * m
    b = cv2.resize(g, (W * ss, HT * ss), interpolation=cv2.INTER_LINEAR); y, x = np.mgrid[0:HT * ss, 0:W * ss].astype(np.float32) / ss; c = np.float32(np.sqrt(.5)); u, v = (x + y) * c / pitch, (y - x) * c / pitch
    th = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + .5; k = cv2.resize(np.clip((th - b) * 7 + .5, 0, 1), (W, HT), interpolation=cv2.INTER_AREA)
    k *= cv2.GaussianBlur(np.clip((m - .25) * 3, 0, 1), (0, 0), .8); return Image.fromarray((np.array(PAPER) * (1 - k[..., None]) + np.array(INK) * k[..., None]).astype(np.uint8))
if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True); n = 0
    for f in sorted(os.listdir(sys.argv[1])):
        i = f[:-4]; im = Image.open(f"{sys.argv[1]}/{f}").convert("RGBA"); s = im.width / 1000
        if i not in hd: print("no head place:", i); continue
        cx, cy, hh = (q * s for q in hd[i]); al = np.asarray(im.getchannel('A')); bot = np.flatnonzero((al > 200).sum(1) > 60)[-1] - 2; w = min(hh * 1.72, im.width, bot * .8); h = w * 5 / 4; x = min(max(cx - w / 2, 0), im.width - w); y = max(0, min(cy - hh * .5 - h * .07, bot - h)); c = im.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, HT), Image.LANCZOS)
        dots(c.convert("RGB"), c.getchannel("A")).save(f"{sys.argv[2]}/{i}.jpg", quality=86); n += 1
    print(n, "portraits in dots")
    if len(sys.argv) > 3:      # players with only a small real photo: the dots carry it
        import onnxruntime as ort; se = ort.InferenceSession(sys.argv[4], providers=["CPUExecutionProvider"]); nm = se.get_inputs()[0].name; det = cv2.FaceDetectorYN.create(sys.argv[5], "", (800, 800), .5)
        for f in sorted(os.listdir(sys.argv[3])):
            im = Image.open(f"{sys.argv[3]}/{f}").convert("RGB").resize((800, 800), Image.BICUBIC); r = det.detect(np.asarray(im)[..., ::-1].copy())[1]
            if r is None: print("no face:", f); continue
            q = np.asarray(im.resize((1024, 1024)), np.float32) / 255 - .5; a = se.run(None, {nm: q.transpose(2, 0, 1)[None]})[0][0, 0]; a = Image.fromarray(((a - a.min()) / (a.max() - a.min()) * 255).astype(np.uint8)).resize((800, 800))
            x, y, fw, fh = max(r, key=lambda z: z[2])[:4]; w = min(fh * 2.35, 640); h = w * 5 / 4; X = min(max(x + fw / 2 - w / 2, 0), 800 - w); Y = min(y - fh * .5, 800 - h); bx = (int(X), int(Y), int(X + w), int(Y + h)); c = im.convert("RGBA"); c.putalpha(a); c = c.crop(bx).resize((W, HT), Image.BICUBIC)
            dots(c.convert("RGB"), c.getchannel("A")).save(f"{sys.argv[2]}/{f[:-4]}.jpg", quality=86); print("real photo:", f)
