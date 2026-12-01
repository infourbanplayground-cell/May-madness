# -*- coding: utf-8 -*-
"""Decode the clips QR out of every rendered PNG, then pack the A4 PDF.

  python3.13 ops/check-heist-clips-qr.py

The code must come back as exactly brand/heist/clips-qr/URL.txt, from the full
image AND from small, phone-camera-sized copies (a sign is scanned from a
metre away, not at 300dpi). Fails otherwise; nothing is packed.
"""
import os, sys

import cv2

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(HERE, "brand", "heist", "clips-qr")
URL = open(os.path.join(DIR, "URL.txt")).read().strip()
det = cv2.QRCodeDetector()
bad = 0
for kind in ("poster", "story"):
    img = cv2.imread(os.path.join(DIR, f"clips-qr-{kind}.png"))
    for w in (img.shape[1], 1080, 720, 480):
        im = cv2.resize(img, (w, int(img.shape[0] * w / img.shape[1])), interpolation=cv2.INTER_AREA)
        got, _, _ = det.detectAndDecode(im)
        ok = got == URL
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {kind} at {w}px wide -> {got or '(nothing)'}")
if bad:
    sys.exit(f"{bad} decode(s) failed")

import img2pdf  # noqa: E402
pdf = os.path.join(DIR, "clips-qr-poster-A4.pdf")
layout = img2pdf.get_layout_fun((img2pdf.mm_to_pt(210), img2pdf.mm_to_pt(297)))
open(pdf, "wb").write(img2pdf.convert(os.path.join(DIR, "clips-qr-poster.png"), layout_fun=layout))
print("packed", os.path.relpath(pdf, HERE))
