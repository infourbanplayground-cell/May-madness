# -*- coding: utf-8 -*-
"""Audio for the SHOWDOWN big-screen preview: the SOFT bed (build-soft-bed.py,
the owner disliked loud music) with a few quiet 8-bit blips laid on the
picture's own events — a coin blip on each point, a falling square sweep for
K.O., a two-note call-up chime, and a short rising arpeggio on FIGHT!.

  CUT=$SP/showdown/showdown-anim.cut.json python3.13 ops/mock-showdown-anim-audio.py
"""
import json, os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.environ["CUT"]))
subprocess.run([sys.executable, os.path.join(HERE, "build-soft-bed.py")], check=True, env=os.environ)
w = wave.open(C["wav"]); SR = w.getframerate(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
w.close()
x = x.reshape(-1, ch) if ch > 1 else x[:, None]
N = len(x); fx = np.zeros(N)


def sq(f0, f1, dur, duty=.5):
    t = np.arange(int(dur * SR)) / SR
    f = f0 + (f1 - f0) * t / dur
    ph = np.cumsum(f) / SR
    s = np.where((ph % 1) < duty, 1.0, -1.0)
    env = np.minimum(1, t / .004) * np.exp(-t * 6 / dur)
    return s * env


def add(sig, t, g):
    i = int(t * SR); j = min(N, i + len(sig))
    if i < N: fx[i:j] += g * sig[: j - i]


for h in C["hits"]:                                  # coin: two quick notes
    add(sq(988, 988, .07), h, .10); add(sq(1319, 1319, .22), h + .07, .09)
add(sq(660, 110, .7, .25), C["ko"], .12)            # K.O. falling sweep
add(sq(523, 523, .12), C["call"], .08); add(sq(784, 784, .3), C["call"] + .14, .08)
add(sq(330, 330, .09), C["vs"], .09)
for k, f in enumerate([523, 659, 784, 1047]):        # FIGHT! arpeggio
    add(sq(f, f, .1 if k < 3 else .35), C["fight"] + k * .07, .08)

# soften the squares: one-pole low-pass
a = np.exp(-2 * np.pi * 3500 / SR); y = np.zeros_like(fx); acc = 0.0
for i in range(N):
    acc = (1 - a) * fx[i] + a * acc; y[i] = acc
out = x + y[:, None]
out /= max(1.0, np.abs(out).max() / .89)
w = wave.open(C["wav"], "w"); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("wrote", C["wav"])
