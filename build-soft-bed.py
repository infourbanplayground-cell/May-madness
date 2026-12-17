# -*- coding: utf-8 -*-
"""A SOFT bed for a short film — warm, quiet, out of the way. All synthesised.

The owner, 17 Dec 2026, on the UPRISING comeback film: "I don't like this type
of music, it's too distracting and in your face". So nothing here hits: no
claps, no stabs, no risers, no stop. A slow chord pad (Am - F - C - G), a soft
low pulse on each bar, a gentle muted pluck arpeggio, all under a low-pass and
mixed quiet, fading in and out. It reads the film's own cut table only for its
length and tempo.

  CUT=<cut.json> python3.13 build-soft-bed.py      (writes the cut's wav path)
"""
import json, os, wave
import numpy as np

SP = ("/tmp/claude-0/-home-user-May-madness/"
      "0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad")
C = json.load(open(os.environ["CUT"]))
DUR = C["dur"]; BPM = min(C.get("bpm", 120), 120) * 0.75        # slower than the picture's cut
SPB = 60.0 / BPM; BAR = 4 * SPB
SR = 44100; N = int(SR * DUR); T = np.arange(N) / SR
OUT = C["wav"]
rng = np.random.default_rng(7)
mix = np.zeros(N)

def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def lp(x, cut):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cut) ** 4)
    return np.fft.irfft(X, len(x))

def add(sig, t, g=1.0):
    i = int(t * SR)
    if i >= N: return
    j = min(N, i + len(sig)); mix[i:j] += g * sig[: j - i]

# chords (midi): Am, F, C, G — voiced low and close
CH = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
bars = int(np.ceil(DUR / BAR))
for b in range(bars):
    t0 = b * BAR; ch = CH[b % 4]
    n = int((BAR + 0.6) * SR); tt = np.arange(n) / SR
    env = np.minimum(1, tt / 0.9) * np.minimum(1, np.maximum(0, (BAR + 0.6 - tt)) / 0.8)
    pad = sum(np.sin(2 * np.pi * note(m) * tt + 0.3 * np.sin(2 * np.pi * 0.25 * tt)) +
              0.4 * np.sin(2 * np.pi * note(m) * 1.003 * tt) for m in ch)
    add(pad * env / len(ch), t0, 0.22)
    # a soft low pulse on the bar: a sine thump, no click
    k = int(0.5 * SR); kt = np.arange(k) / SR
    add(np.sin(2 * np.pi * (note(ch[0] - 12)) * kt) * np.exp(-kt / 0.22) * np.minimum(1, kt / 0.01), t0, 0.35)
    # muted pluck arpeggio, eighths, very quiet
    for s in range(8):
        m = ch[[0, 1, 2, 3, 2, 1, 2, 3][s]] + 12
        p = int(0.35 * SR); pt = np.arange(p) / SR
        add(np.sin(2 * np.pi * note(m) * pt) * np.exp(-pt / 0.12) * np.minimum(1, pt / 0.005), t0 + s * SPB / 2, 0.06)

mix = lp(mix, 2400)
mix += rng.normal(0, 0.0015, N)                       # a little air, nothing more
fade = np.minimum(1, T / 1.2) * np.minimum(1, np.maximum(0, DUR - T) / 1.8)
mix *= fade
mix *= 10 ** (-16 / 20) / (np.sqrt(np.mean(mix ** 2)) + 1e-9)   # quiet: about -16 dB RMS
peak = np.max(np.abs(mix))
if peak > 0.6: mix *= 0.6 / peak                      # well clear of clipping
os.makedirs(os.path.dirname(OUT), exist_ok=True)
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
st = np.stack([mix, np.roll(mix, int(0.011 * SR))], 1)  # a touch of width
w.writeframes((np.clip(st, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
print(f"{OUT}  {DUR:.1f}s  {BPM:.0f} bpm  peak {20*np.log10(np.max(np.abs(mix))):.1f} dB  rms {20*np.log10(np.sqrt(np.mean(mix**2))):.1f} dB")
