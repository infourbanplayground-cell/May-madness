# -*- coding: utf-8 -*-
"""Decode every court QR sign out of its rendered PNG, then pack the A4 PDFs.

  python3.13 ops/check-clips-qr.py

Each sign must decode to ITS OWN url (brand/clips-qr/urls.json) — the record
sign opening the highlights page would look perfect and be useless — from the
full image and from phone-camera-sized copies. Nothing is packed on a failure.
"""
import json, os, sys

import cv2

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(HERE, "brand", "clips-qr")
URLS = json.load(open(os.path.join(DIR, "urls.json")))
det = cv2.QRCodeDetector()
bad = 0
for name, url in URLS.items():
    for kind in ("poster", "story"):
        img = cv2.imread(os.path.join(DIR, f"{name}-{kind}.png"))
        for w in (img.shape[1], 1080, 720, 480):
            im = cv2.resize(img, (w, int(img.shape[0] * w / img.shape[1])), interpolation=cv2.INTER_AREA)
            got, _, _ = det.detectAndDecode(im)
            ok = got == url
            bad += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {name}-{kind} at {w}px -> {got or '(nothing)'}")
if bad:
    sys.exit(f"{bad} decode(s) failed")

import img2pdf  # noqa: E402
layout = img2pdf.get_layout_fun((img2pdf.mm_to_pt(210), img2pdf.mm_to_pt(297)))
for name in URLS:
    pdf = os.path.join(DIR, f"{name}-poster-A4.pdf")
    open(pdf, "wb").write(img2pdf.convert(os.path.join(DIR, f"{name}-poster.png"), layout_fun=layout))
    print("packed", os.path.relpath(pdf, HERE))
