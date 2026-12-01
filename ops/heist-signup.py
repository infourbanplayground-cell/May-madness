# -*- coding: utf-8 -*-
"""The WhatsApp sign-up sheet for a Muscat Heist night, from the terminal.

It runs brand/heist/heist-signup-text.js — the SAME function the app's sign-up
sheet uses — through node, so this post and the app's draft cannot drift. Every
fact comes from heist-season.json.

  python3 ops/heist-signup.py 1      # Wed 2 Dec
  python3 ops/heist-signup.py 8      # Mon 28 Dec, double

The table ("Most Wanted") only appears in the app's draft, which has the
engine to compute it; before night one there is no table to show anyway.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    cfg = json.load(open(os.path.join(HERE, "heist-season.json")))
    if not 1 <= n <= len(cfg["nights"]):
        raise SystemExit(f"night {n}: this volume has {len(cfg['nights'])}")
    date = cfg["nights"][n - 1]
    js = (f"const {{mhSignupText}} = require({json.dumps(os.path.join(HERE, 'brand/heist/heist-signup-text.js'))});"
          f"process.stdout.write(mhSignupText({json.dumps(cfg)}, {json.dumps({'date': date, 'played': cfg['nights'][:n - 1]})}));")
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout
    # the claims, checked against the config they came from
    assert f"{cfg['entry']} OMR per player" in out and f"{cfg['voucher']} OMR voucher" in out
    assert ("DOUBLE POINTS" in out) == (date in cfg["doubleNights"])
    assert cfg["episodes"][n - 1]["title"].upper() in out
    assert f"https://{cfg['host']}" in out, "the link is missing"
    path = os.path.join(HERE, "brand", "heist", "posts", f"signup-night-{n}.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(out + "\n")
    print(out)
    print(f"\n--- {os.path.relpath(path, HERE)}", file=sys.stderr)


if __name__ == "__main__":
    main()
