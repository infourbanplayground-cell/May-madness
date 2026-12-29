#!/usr/bin/env python3
"""The WhatsApp sign-up list for a HEADLINERS night: python3 ops/headliners-signup.py <night> [reveal]
Runs the app's own function. `reveal` names the sound, and is refused before the night's reveal day."""
import json, os, subprocess, sys
from datetime import datetime, timedelta, timezone
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; S = json.load(open(R + "headliners-season.json")); n = int(sys.argv[1]); G = next(g for g in S["genres"] if g["night"] == n); o = {"date": S["nights"][n - 1]}
if "reveal" in sys.argv:
    assert datetime.now(timezone(timedelta(hours=4))).strftime("%Y-%m-%dT%H") >= G["reveal"] + "T12", f"night {n} is secret until {G['reveal']} at noon"; o["sound"] = G["genre"]
T = {k: v for k, v in S.items() if k != "genres"}; out = subprocess.run(["node", "-e", f"process.stdout.write(require({json.dumps(R + 'brand/headliners/headliners-signup-text.js')}).mhSignupText({json.dumps(T)},{json.dumps(o)}))"], capture_output=True, text=True, check=True).stdout
assert "sound" in o or not any(g["genre"].lower() in out.lower() for g in S["genres"]), "a secret genre is in the post"; assert "voucher" in out and ("DOUBLE" in out) == (o["date"] in S["doubleNights"]); print(out)
