# -*- coding: utf-8 -*-
"""The score for THEY'RE ALL COMING (build-heist-ep-charge.py), cued to the
picture's own cut JSON:

  the score     a slow heartbeat and a low drone under the champions
  the warning   the heartbeat doubles, a rumble rises
  the charge    every arrival is a whoosh that peaks as the player passes the
                camera, and a tom hit; arrivals accelerate, so the drums do
  the standoff  one huge hit and a held chord
  the stop      silence, then the last hit on the date, ringing out

  CUT=$SP/heist-ep-charge.cut.json python3.13 build-heist-charge-audio.py
"""
import json
import os
import wave

import numpy as np

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
C = json.load(open(os.environ.get("CUT") or os.path.join(SP, "heist-ep-charge.cut.json")))
DUR, SC, ARR, STOP, OUT = C["dur"], C["scenes"], C["arrivals"], C["stop"], C["wav"]
LIFE = 1.05
SR = 44100
N = int(SR * DUR)
T = np.arange(N) / SR
rng = np.random.default_rng(10)
mix = np.zeros(N)


def at(t):
    return int(round(t * SR))


def add(sig, t, g=1.0):
    i = at(t)
    if i >= N or i < 0:
        return
    j = min(N, i + len(sig))
    mix[i:j] += g * sig[: j - i]


def env(n, a=0.002, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def smooth(x, fc):
    n = max(3, int(SR / fc / 2))
    k = np.hanning(n * 2 + 1)
    return np.convolve(x, k / k.sum(), mode="same")


def sweep_boom(f0, f1, dur, d):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.05)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, d)


def saw(f, n, det=0.006):
    t = np.arange(n) / SR
    s = np.zeros(n)
    for dd in (-det, 0, det):
        ph = f * (1 + dd) * t
        s += 2 * (ph - np.floor(ph + 0.5))
    return s / 3


def chord(freqs, dur, fc=2000, d=None):
    n = int(dur * SR)
    return smooth(sum(saw(f, n) for f in freqs) / len(freqs), fc) * env(n, 0.006, d or dur / 3)


def heart():
    a = sweep_boom(90, 45, 0.3, 0.07)
    s = np.zeros(int(0.5 * SR))
    s[:len(a)] += a
    b = 0.7 * sweep_boom(80, 42, 0.3, 0.06)
    s[int(0.2 * SR):int(0.2 * SR) + len(b)] += b
    return s


def whoosh(dur):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    u = np.linspace(0, 1, n)
    shape = u ** 3 * np.exp(-((u - 0.85) / 0.08) ** 2 * (u > 0.85))
    lo = smooth(x, 600)
    hi = x - smooth(x, 2500)
    return (lo * (1 - u) + 0.5 * hi * u) * shape


D2, F2, A2, Bb1, D3, F3, A3, D4 = 73.42, 87.31, 110.0, 58.27, 146.83, 174.61, 220.0, 293.66
s_warn, s_charge, s_stand, s_ask = SC[1], SC[2], SC[3], SC[4]

# drone under everything until the stop, rising
drone = np.sin(2 * np.pi * D2 / 2 * T) + 0.5 * np.sin(2 * np.pi * A2 / 2 * T * 1.003)
drone *= np.clip(T / 1.0, 0, 1) * (0.08 + 0.10 * np.clip(T / s_stand, 0, 1)) * (T < STOP)
mix += drone

# the heartbeat: slow under the champions, doubling at the warning, gone in the charge
t = 0.2
while t < s_charge:
    add(heart(), t, 0.55 if t < s_warn else 0.7)
    t += 0.86 if t < s_warn else 0.43

# rumble into the charge
n = at(s_stand) - at(s_warn)
rum = smooth(rng.standard_normal(n), 120) * np.linspace(0.2, 1, n)
mix[at(s_warn):at(s_stand)] += 0.5 * rum

# the charge: a whoosh peaking as each player passes the camera, a tom on the pass
for k, a in enumerate(ARR):
    add(whoosh(LIFE * 0.9), a, 0.16)
    add(sweep_boom(160 - 2 * (k % 6), 70, 0.4, 0.09), a + LIFE * 0.78, 0.45)
# a kick grid under the charge, quickening with the arrivals
t, step = s_charge, 0.5
while t < s_stand - 0.02:
    add(sweep_boom(140, 48, 0.4, 0.14), t, 0.6)
    step = max(0.2, step * 0.93)
    t += step

# the standoff: one huge hit and a held chord
add(sweep_boom(110, 32, 1.8, 0.9), s_stand, 1.0)
add(chord([D2, D3, F3, A3, D4], STOP - s_stand + 0.2, 2200, d=1.3), s_stand, 0.5)

# the last hit on the date
add(sweep_boom(110, 32, 1.8, 1.1), s_ask, 1.0)
add(chord([D2, D3, F3, A3, D4], DUR - s_ask, 2400, d=1.5), s_ask, 0.6)

i0, i1 = at(STOP), at(s_ask)
mix[i0:i1] = 0
f = int(0.008 * SR)
mix[i0 - f:i0] *= np.linspace(1, 0, f)
mix = smooth(mix, 6500)
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
mix /= np.max(np.abs(mix)) / 0.89
tail = int(0.4 * SR)
mix[-tail:] *= np.linspace(1, 0, tail)


def rms(a, b):
    seg = mix[at(a):at(b)]
    return 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)


lv = {"score": rms(0.2, s_warn), "warn": rms(s_warn, s_charge), "charge1": rms(s_charge, (s_charge + s_stand) / 2),
      "charge2": rms((s_charge + s_stand) / 2, s_stand), "stand": rms(s_stand, STOP), "stop": rms(STOP + 0.01, s_ask - 0.01),
      "ask": rms(s_ask, s_ask + 1.2)}
assert np.max(np.abs(mix)) < 0.95
assert lv["charge2"] > lv["charge1"] > lv["score"], f"the charge must build: {lv}"
assert lv["stop"] < lv["stand"] - 40, f"the stop is not silent: {lv}"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with wave.open(OUT, "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(OUT, f"{DUR}s  " + "  ".join(f"{k} {v:.1f}" for k, v in lv.items()))
