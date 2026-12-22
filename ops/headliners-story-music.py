# -*- coding: utf-8 -*-
"""Quiet beds for the four HEADLINERS story films, all synthesised (nothing to license). The owner
does not like music that is "in your face": no risers, no stabs, soft drums, low-passed, about -17 dB.
Reads headliners-films.json, so what lands on screen lands on a beat (100 bpm).
  1 a muffled record that opens up when "Turn it up" lands   2, 3 a warm groove   4 palm-muted guitar"""
import json, os, wave
import numpy as np
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
C = json.load(open(os.path.join(SP, "headliners-films.json"))); SR = 44100; B = 60 / C["bpm"]
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def lp(x, cut):
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / cut) ** 4), len(x))
def ks(m, d, damp, r):                      # a plucked string
    P = int(SR / f(m)); b = r.uniform(-1, 1, P); b = (b + np.roll(b, 1)) / 2; o = np.empty(int(d * SR))
    for i in range(0, len(o), P):
        k = min(P, len(o) - i); o[i:i + k] = b[:k]; b = damp * (b + np.roll(b, 1)) / 2
    return o
CH = [[45, 57, 60, 64, 67], [41, 57, 60, 64, 65], [48, 55, 59, 64, 67], [43, 55, 59, 62, 69]]     # Am7 Fmaj7 Cmaj7 Gadd9
for n in "123456":
    c = C[n]; D = c["dur"]; N = int(D * SR); T = np.arange(N) / SR; r = np.random.default_rng(int(n)); mix = np.zeros(N)
    def add(s, t, g):
        i = int(round(t * SR))
        if 0 <= i < N: k = min(N - i, len(s)); mix[i:i + k] += g * s[:k]
    tt = np.arange(int(.35 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 * tt + 14 * (1 - np.exp(-tt * 30)) / 3)) * np.exp(-tt * 11) * np.minimum(1, tt / .004)
    hat = lp(np.diff(r.normal(0, 1, len(tt) + 1)), 7000) * np.exp(-tt * 60); rim = lp(r.normal(0, 1, len(tt)), 2200) * np.exp(-tt * 34) * np.minimum(1, tt / .003)
    beats = int(D / B)
    for b in range(beats + 1):
        t = b * B; ch = CH[(b // 4) % 4]
        if n != "4":
            if b % 4 == 0:                  # an electric-piano chord, let ring
                e = np.arange(int(4.4 * B * SR)) / SR; env = np.exp(-e * .9) * np.minimum(1, e / .015) * np.minimum(1, (e[-1] - e) / .2)
                add(sum(np.sin(2 * np.pi * f(m) * e + .7 * np.exp(-e * 3) * np.sin(2 * np.pi * f(m) * 2 * e)) for m in ch[1:]) * env, t, .085)
            e = np.arange(int(.5 * SR)) / SR; bs = lambda m: np.sin(2 * np.pi * f(m) * e) * np.exp(-e * 4) * np.minimum(1, e / .008)
            if b % 4 in (0, 2): add(bs(ch[0]), t, .30)
            if b % 4 == 2: add(bs(ch[0] + 7), t + B * .5, .20)
            if b % 2 == 0: add(kick, t, .34)
            else: add(rim, t, .10)
            for k in (0, .5): add(hat, t + (k + (.06 if k else 0)) * B, .035)
        else:                               # rock, at arm's length: muted chugs, open chords when things land
            root = [40, 40, 43, 45][(b // 4) % 4]
            if t < c["stamp"] - .01:
                if t >= 1.2 - .01:
                    for k in (0, .5): [add(ks(root + q, .22, .93, r), t + k * B, .20) for q in (0, 7, 12)]
            elif (t - c["stamp"]) % (2 * B) < .01: [add(ks(root + q, 2 * B + .5, .994, r), t + q * .0012, .20) for q in (0, 7, 12, 16)]
            if t >= 1.2 - .01: add(kick if b % 2 == 0 else rim, t, .36 if b % 2 == 0 else .16); add(hat, t, .04); add(hat, t + B / 2, .03)
    if n == "4": mix = np.tanh(lp(mix, 2600) * 1.3) / 1.3
    mix = lp(mix, 5200); mix = mix - .86 * lp(mix, 230)      # a phone speaker plays nothing under ~250 Hz
    if n in "15":                            # the record is in the next room until "Turn it up"
        o = np.clip((T - c["stop"] + .1) / 1.4, 0, 1); mix = lp(mix, 300) * .8 * (1 - o) + mix * o
    if n != "4":                            # vinyl
        ck = np.zeros(N); ix = r.integers(0, N, int(D * 9)); ck[ix] = r.uniform(-1, 1, len(ix)); mix += lp(ck, 5000) * .10 + r.normal(0, .0016, N)
    mix *= np.minimum(1, T / .25) * np.minimum(1, (D - T) / 1.4)
    mix *= 10 ** (-17 / 20) / np.sqrt(np.mean(mix ** 2)); pk = np.abs(mix).max(); mix *= min(1, .7 / pk)
    hi = np.abs(np.fft.rfft(mix)) ** 2; q = np.fft.rfftfreq(N, 1 / SR); harsh = hi[q > 3000].sum() / hi.sum(); assert harsh < .08, harsh
    mid = hi[(q > 300) & (q < 4000)].sum() / hi.sum(); assert mid > .4, f'film {n}: a phone would play almost nothing ({mid:.2f})'
    w = wave.open(os.path.join(SP, f"hl-story-{n}.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([mix, np.roll(mix, 380)], 1) * 32767).astype("<i2").tobytes()); w.close()
    print(n, f"{D}s peak {20 * np.log10(np.abs(mix).max()):.1f} rms {20 * np.log10(np.sqrt(np.mean(mix ** 2))):.1f} above 3k {harsh * 100:.1f}%", "per second", [round(20 * np.log10(np.sqrt(np.mean(mix[i * SR:(i + 1) * SR] ** 2)) + 1e-6)) for i in range(int(D))])
