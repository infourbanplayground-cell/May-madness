# -*- coding: utf-8 -*-
"""Head places on the studio portraits, for heads.json: YuNet finds the face (eyes, chin), the hair is counted in.
  python3.13 ops/headliners-heads.py <yunet.onnx> <sheet.jpg>      reads brand/headliners/portraits/new, writes brand/headliners/heads.json"""
import json, os, sys
import cv2, numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = H + "/brand/headliners/portraits/new"; J = H + "/brand/headliners/heads.json"; hd = json.load(open(J)); det = cv2.FaceDetectorYN.create(sys.argv[1], "", (1080, 1350), .6); tiles = []
for f in sorted(os.listdir(D)):
    im = cv2.imread(f"{D}/{f}"); r = det.detect(im)[1]; assert r is not None, f; x, y, w, h = min(r, key=lambda q: q[1])[:4]      # the highest: a racket can look like a face
    bg = np.median(im[:40, :, :].reshape(-1, 3), 0); cx = x + w / 2; col = np.abs(im[:int(y + h * .3), int(cx - w * .2):int(cx + w * .2)].astype(float) - bg).sum(2).mean(1); up = np.flatnonzero(col > 70); top = max(y - h * .55, up[0] if len(up) else y - h * .25); bot = y + h * 1.0; k = 1000 / 1080
    hd[f[:-4]] = [round(cx * k), round((top + bot) / 2 * k), round((bot - top) * k)]; q = (bot - top) * 1.5; c = im[max(0, int((top + bot) / 2 - q * .52)):int((top + bot) / 2 + q * .48), max(0, int(cx - q / 2)):int(cx + q / 2)]; cv2.line(im, (int(cx - 90), int(top)), (int(cx + 90), int(top)), (0, 255, 0), 5); cv2.line(im, (int(cx - 90), int(bot)), (int(cx + 90), int(bot)), (0, 0, 255), 5); tiles.append(cv2.resize(im[:900], (150, 125)))
json.dump(hd, open(J, "w")); n = 14; tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % n); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(tiles[i:i + n]) for i in range(0, len(tiles), n)])); print(len(os.listdir(D)), "heads")
