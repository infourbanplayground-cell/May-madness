# -*- coding: utf-8 -*-
"""A batch for the owner's image tool: four players on one sheet, numbered and named.
  python3.13 ops/headliners-batch.py <portraits dir> <state.json> <out.jpg> <id> <id> <id> <id>      adults only; never p_mqf8rb1i_seau4"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
import io, os
from fontTools.ttLib import TTFont
SRC, ST, OUT, *ids = sys.argv[1:]; assert len(ids) == 4 and "p_mqf8rb1i_seau4" not in ids
d = json.load(open(ST)); N = {p["id"]: p["name"] for p in (d.get("players") or d["state"]["players"])}
f = TTFont(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand/headliners/fonts/FamiljenGrotesk-latin.woff2")); f.flavor = None; b = io.BytesIO(); f.save(b); b.seek(0); F = ImageFont.truetype(b, 64)
W, H, B = 1080, 1107, 110; im = Image.new("RGB", (W * 2 + 20, (H + B) * 2 + 20), "white"); g = ImageDraw.Draw(im)
for i, p in enumerate(ids):
    x, y = i % 2 * (W + 20), i // 2 * (H + B + 20); a = Image.open(f"{SRC}/{p}.jpg").convert("RGB").resize((1080, 1350)).crop((0, 0, W, H)); im.paste(a, (x, y + B)); g.text((x + 24, y + B / 2), f"{i + 1}  {N[p]}", font=F, fill="black", anchor="lm")      # the painted name banner at the foot is cut off
im.save(OUT, quality=90); print(OUT, im.size, [N[p] for p in ids])
