# -*- coding: utf-8 -*-
"""The studio portraits as the app shows them (cards, round faces): cropped closer, head in the same place on everyone.
  python3.13 ops/headliners-studio.py <out dir>     then tar it to /var/www/headliners.urbanpadel.om/public/studio (heist-api answers HEADLINERS with these)"""
import json, os, sys
from PIL import Image
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = H + "/brand/headliners/portraits/new"; hd = json.load(open(H + "/brand/headliners/heads.json")); os.makedirs(sys.argv[1], exist_ok=True)
for f in os.listdir(D):
    im = Image.open(f"{D}/{f}"); cx, cy, hh = (v * 1.08 for v in hd[f[:-4]]); w = min(hh * 1.72, 1080); h = w * 5 / 4; x = min(max(cx - w / 2, 0), 1080 - w); y = max(0, min(cy - hh * .5 - h * .07, 1350 - h)); im.crop((int(x), int(y), int(x + w), int(y + h))).resize((864, 1080), Image.LANCZOS).save(f"{sys.argv[1]}/{f}", quality=88)
