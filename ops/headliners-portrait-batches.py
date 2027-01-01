# -*- coding: utf-8 -*-
"""Prompts for the owner's image tool, four players each, with photo links (he found links better than a sheet).
  python3.13 ops/headliners-portrait-batches.py <portraits dir> <state.json>  -> brand/headliners/portraits/BATCHES.txt + batches.json
The answer is one 2 x 2 picture; cut it by batches.json. Adults only: p_mqf8rb1i_seau4 is never in a batch."""
import hashlib, json, os, sys
SRC, ST = sys.argv[1:3]; D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand/headliners/portraits"); d = json.load(open(ST)); P = {p["id"]: p for p in (d.get("players") or d["state"]["players"])}
NO = {"p_mqf8rb1i_seau4"}; COVER = {"p_mpv748m8_drdo3", "p_mrw1wb8w_w0vsa", "p_msd9cbw4_1nl82", "p_mr98bzjt_yhiyj"}      # their own batch: clothes and head covering stay as they are
def pts(p):
    v = P[p].get("prevSeriesPts") or {}; h = next((v[k] for k in v if "Heist" in k), 0); return (-float(h or 0), -sum(float(x or 0) for x in v.values()))
seen, ids = set(), []
for p in sorted((f[:-4] for f in os.listdir(SRC) if f.endswith(".jpg") and f[:-4] in P and f[:-4] not in NO), key=pts):
    h = hashlib.md5(open(f"{SRC}/{p}.jpg", "rb").read()).hexdigest()
    if h not in seen: seen.add(h); ids.append(p)
a = [p for p in ids if p not in COVER]; B = [a[i:i + 4] for i in range(0, len(a), 4)] + [[p for p in ids if p in COVER]]
POSE = ["Arms crossed", "Holding a padel racket over one shoulder", "Hands in pockets, slight smile", "Holding a padel racket against the chest"]; POS = ["top left", "top right", "bottom left", "bottom right"]; WORD = {1: "one", 2: "two", 3: "three", 4: "four"}
def prompt(b):
    n = len(b); cov = b[0] in COVER
    return f"""Make a new portrait of each of these {WORD[n]} people. Open each link and use that picture as the reference for that person:

""" + "\n".join(f"Photo {i + 1} ({P[p]['name'].strip()}): https://headliners.urbanpadel.om/players/{p}.jpg" for i, p in enumerate(b)) + f"""

If you cannot open any of the links, stop and tell me. Do not invent a face.

Return ONE image: a 2 x 2 grid of equal portraits. {", ".join(f"Photo {i + 1} {POS[i]}" for i in range(n))}.{" Leave the other squares plain grey." if n < 4 else ""} Whole image 4:5 upright, at the highest resolution you can. No borders and no gaps.

Most important: keep each person's face, hair, hairline, beard, moustache, glasses, cap, skin tone, age and build exactly as in the photo. Their friends must recognise them at once. Do not make them look alike, do not beautify, do not merge or swap faces. Ignore the names, backgrounds and lettering in the photos.

Look: a music magazine photo shoot. Real photographs, not paintings. Each person alone, from the waist up, head in the upper third with space above the hair, both shoulders visible, looking at the camera, confident.
Clothes: {"keep the same kind of clothes, the same head covering and the same covered arms as in the photo, in plain black, no logos." if cov else "plain black T-shirt, no logos."}
Background: plain warm grey studio wall, the same in all.
Light: one large soft window light from the left, the same in all. Natural skin with pores, fine film grain. No glow, no neon, no smoke.

Poses:
""" + "\n".join(f"{i + 1}. {POSE[i]}" for i in range(n)) + "\n\nNo text, no numbers, no names, no logos, no watermark."
B = [b for b in B if b]; os.makedirs(D, exist_ok=True); json.dump([[dict(id=p, name=P[p]["name"]) for p in b] for b in B], open(f"{D}/batches.json", "w"), ensure_ascii=False, indent=1)
open(f"{D}/BATCHES.txt", "w").write("HEADLINERS: NEW PORTRAITS, FOUR PLAYERS AT A TIME\nAdults only, and ask the player first. Skip a batch, or delete a line, for anyone under 18.\nSend each result back with its batch number.\n\n" + "\n\n\n".join(f"========== BATCH {i + 1}: {', '.join(P[p]['name'].strip() for p in b)} ==========\n\n{prompt(b)}" for i, b in enumerate(B)) + "\n")
print(len(ids), "players", len(B), "batches"); [print(i + 1, [P[p]["name"] for p in b]) for i, b in enumerate(B)]
