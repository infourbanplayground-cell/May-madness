# -*- coding: utf-8 -*-
"""The score for the Heist MOVIE teaser (build-heist-ep-movie.py), driven by
the STORY, not by a beat grid (owner, 5 Dec 2026: "music is not connected to
the plot"). Every sound is placed on a cue the picture writes into its cut
JSON:

  arrival   no beat — night air, an engine idling in, the car door at `door`
  the plan  a clock ticking; a slap as each champion's polaroid lands (`drops`)
  the phone the clock STOPS; the phone buzzes twice (`buzz`) in near silence
  the call  `answer`: a low swell, a pulse creeping in under the dialogue
  roll call the beat starts: a kick and a hit on every name (`roll`)
  `riser`   a riser and a snare roll into
  `drop`    the walk — the full beat
  `stop`    dead silence, then `hit`: one last chord on the date, ringing out

All synthesised (nothing to license), 44.1k mono.
  CUT=$SP/heist-ep-movie.cut.json python3.13 build-heist-movie-audio.py
"""
import json
import os
import wave

import numpy as np

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
C = json.load(open(os.environ.get("CUT") or os.path.join(SP, "heist-ep-movie.cut.json")))
DUR, Q, OUT = C["dur"], C["cues"], C["wav"]
SR = 44100
N = int(SR * DUR)
T = np.arange(N) / SR
rng = np.random.default_rng(10)
mix = np.zeros(N)
BEAT = 0.6                                   # 100bpm, the roll call's spacing


def at(t):
    return int(round(t * SR))


def add(sig, t, g=1.0):
    i = at(t)
    if i >= N:
        return
    j = min(N, i + len(sig))
    mix[i:j] += g * sig[: j - i]


def env(n, a=0.002, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for k in range(len(x)):
        acc = (1 - a) * x[k] + a * acc
        y[k] = acc
    return y


def lp_fast(x, fc):
    # one-pole low-pass via FFT-free recursion is slow in Python; approximate with a short FIR
    n = max(3, int(SR / fc / 2))
    k = np.hanning(n * 2 + 1)
    k /= k.sum()
    return np.convolve(x, k, mode="same")


def tone(f, dur, a=0.005, d=0.5, harm=(1.0, 0.4, 0.15)):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(g * np.sin(2 * np.pi * f * (h + 1) * t) for h, g in enumerate(harm))
    return s * env(n, a, d)


def saw(f, n, det=0.006):
    t = np.arange(n) / SR
    s = np.zeros(n)
    for dd in (-det, 0, det):
        ph = f * (1 + dd) * t
        s += 2 * (ph - np.floor(ph + 0.5))
    return s / 3


def chord(freqs, dur, bright=2200, d=None):
    n = int(dur * SR)
    s = sum(saw(f, n) for f in freqs) / len(freqs)
    return lp_fast(s, bright) * env(n, 0.006, d or dur / 3)


def kick():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.16)


def boom(d=0.7):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    f = 32 + 80 * np.exp(-t / 0.09)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, d)


def noise(dur, fc, a=0.001, d=0.05):
    n = int(dur * SR)
    return lp_fast(rng.standard_normal(n), fc) * env(n, a, d)


def tick(hi=True):
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    f = 3100 if hi else 2500
    return np.sin(2 * np.pi * f * t) * env(n, 0.0003, 0.004) + 0.3 * noise(0.03, 6000, 0.0003, 0.003)


def knock():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 520 * t) * env(n, 0.0005, 0.035) + 0.6 * np.sin(2 * np.pi * 180 * t) * env(n, 0.001, 0.06)
    return s + 0.25 * noise(0.25, 3000, 0.0005, 0.01)


def buzz(dur=0.34):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 165 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t))
    s = lp_fast(s, 1400) * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.02)
    return s + 0.15 * lp_fast(rng.standard_normal(n), 2500) * np.minimum(1, (dur - t) / 0.02)


def door():
    s = 0.9 * boom(0.12)[: int(0.5 * SR)] + 0.5 * noise(0.5, 900, 0.001, 0.05)
    s[: int(0.25 * SR)] += 0.25 * knock()
    return s


D1, D2, F2, A2, Bb1, C3, D3, F3, A3, D4 = 36.71, 73.42, 87.31, 110.0, 58.27, 130.81, 146.83, 174.61, 220.0, 293.66
door_t, drops, (b1, b2), ans = Q["door"], Q["drops"], Q["buzz"], Q["answer"]
roll, riser_t, drop, stop, hit = Q["roll"], Q["riser"], Q["drop"], Q["stop"], Q["hit"]

# ── night air: a low wind bed under everything before the drop ──────────────
air = lp_fast(rng.standard_normal(N), 300) * 0.5
air *= np.clip(np.minimum(T / 0.8, 1), 0, 1) * np.where(T < drop, 1.0, 0.0)
mix += 0.10 * air

# ── arrival: an engine idling in, the door ─────────────────────────────────
eng = (np.sin(2 * np.pi * 42 * T) + 0.5 * np.sin(2 * np.pi * 84 * T)) * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * T))
eng *= np.clip(T / 1.6, 0, 1) * np.clip((door_t - T) / 0.25, 0, 1)
mix += 0.16 * eng
add(door(), door_t, 0.55)

# ── the plan: a clock, and the ball placed on the blueprint ─────────────────
t, k = 2.6, 0
while t < b1 - 0.1:
    add(tick(k % 2 == 0), t, 0.35)
    t += 0.5
    k += 1
for d in drops:  # the champions' polaroids slap down on the plan
    add(knock(), d, 0.55)
    add(noise(0.12, 2500, 0.0005, 0.03), d, 0.3)
# a low drone under the plan, the first music
dr = (np.sin(2 * np.pi * D2 * T) + 0.4 * np.sin(2 * np.pi * A2 * T * 1.002)) * np.clip((T - 2.6) / 1.5, 0, 1)
mix += 0.07 * dr * np.where((T > 2.6) & (T < b1), 1.0, 0.0)

# ── the phone: the clock has stopped; two buzzes in near-silence ────────────
add(buzz(), b1, 0.32)
add(buzz(), b2, 0.32)

# ── the call: a swell and a pulse creeping in under the dialogue ────────────
sw_n = at(roll[0]) - at(ans)
add(chord([D2, A2, D3, F3], sw_n / SR + 0.4, 900, d=2.0) * np.linspace(0.3, 1, int((sw_n / SR + 0.4) * SR)), ans, 0.35)
add(boom(0.5), ans, 0.35)
t = ans
while t < roll[0] - 0.01:
    add(tone(D2, 0.25, 0.004, 0.08), t, 0.25 + 0.25 * (t - ans) / (roll[0] - ans))
    t += BEAT / 2

# ── the roll call: the beat starts; a hit on every name ────────────────────
t, k = roll[0], 0
while t < riser_t - 0.01:
    add(kick(), t, 0.85)
    add(tone(D2 if k % 4 < 2 else F2, BEAT * 0.9, 0.004, 0.2), t, 0.30)
    add(noise(0.05, 7000, 0.0005, 0.012), t + BEAT / 2, 0.22)
    t += BEAT
    k += 1
for j, r in enumerate(roll):
    add(chord([D3 * (1.122 ** j), A3 * (1.122 ** j)], 0.5, 1800, 0.12), r, 0.30)

# ── into the drop: a riser and a tightening snare roll ─────────────────────
n = at(drop) - at(riser_t)
ramp = np.linspace(0, 1, n) ** 2
mix[at(riser_t):at(drop)] += 0.30 * lp_fast(rng.standard_normal(n), 3000) * ramp
t, step = riser_t, 0.15
while t < drop - 0.03:
    add(noise(0.08, 4000, 0.0005, 0.03), t, 0.18 + 0.25 * (t - riser_t) / (drop - riser_t))
    step = max(0.04, step * 0.82)
    t += step

# ── the walk: the full beat ────────────────────────────────────────────────
add(boom(0.9), drop, 0.9)
add(chord([D2 * 2, F3, A3, D4], 1.6, 2600), drop, 0.45)
t, k = drop, 0
walk = [D2, D2, Bb1 * 2, Bb1 * 2, C3 / 2 * 2, C3, A2, A2]
while t < stop - 0.02:
    add(kick(), t, 0.95)
    add(tone(walk[k % len(walk)], BEAT * 0.9, 0.004, 0.25), t, 0.38)
    if k % 2 == 1:
        add(noise(0.18, 3500, 0.001, 0.06), t, 0.40)
    add(noise(0.05, 7500, 0.0005, 0.012), t + BEAT / 2, 0.25)
    if k % 4 == 0:
        add(chord([D3, F3, A3], 0.5, 2000, 0.15), t, 0.22)
    t += BEAT
    k += 1

# ── the last hit on the date, ringing out ──────────────────────────────────
add(boom(1.2), hit, 1.0)
add(chord([D2, D3, F3, A3, D4], DUR - hit, 2400, d=1.4), hit, 0.6)

# silence the stop for real
i0, i1 = at(stop), at(hit)
mix[i0:i1] = 0
f = int(0.008 * SR)
mix[i0 - f:i0] *= np.linspace(1, 0, f)

mix = lp_fast(mix, 6000)
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
mix /= np.max(np.abs(mix)) / 0.89
tail = int(0.4 * SR)
mix[-tail:] *= np.linspace(1, 0, tail)


def rms(a, b):
    seg = mix[at(a):at(b)]
    return 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)


lv = {"arrival": rms(0.3, 2.5), "plan": rms(2.7, b1 - 0.05), "phone": rms(b1, ans - 0.02),
      "call": rms(ans + 0.1, roll[0] - 0.05), "roll": rms(roll[0], riser_t), "walk": rms(drop + 0.05, stop - 0.05),
      "stop": rms(stop + 0.01, hit - 0.01), "hit": rms(hit, hit + 1.2)}
assert np.max(np.abs(mix)) < 0.95, "clipping"
assert lv["walk"] > lv["roll"] > lv["call"] > lv["plan"], f"the score must build with the story: {lv}"
assert lv["stop"] < lv["walk"] - 40, f"the stop is not silent: {lv}"
assert lv["hit"] >= lv["walk"] - 3, f"the last hit must land: {lv}"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with wave.open(OUT, "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(OUT, f"{DUR}s  " + "  ".join(f"{k} {v:.1f}" for k, v in lv.items()))
