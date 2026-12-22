# -*- coding: utf-8 -*-
"""Sound for the 3D HEADLINERS teaser: a warm, low groove at 100 bpm, all synthesised, plus what you SEE:
the needle dropping, the ball hitting the speaker, each letter as a note going up the scale, the ball landing.
Soft on purpose (the owner dislikes music that is "in your face"); most of it above 250 Hz so a phone plays it.
  python3.13 ops/headliners-film3d-music.py   -> $SP/film3d.wav"""
import os, wave
import numpy as np
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
SR = 44100; D = 11.4; B = .6; N = int(D * SR); T = np.arange(N) / SR; r = np.random.default_rng(4)
CUT = [0, 2.4, 4.8, 8.1]; SPK = [2.7, 3.3, 3.9, 4.5]; LET = [4.8 + .3 * i for i in range(10)]; REC = [(8.4, 1), (9.0, .5), (9.3, .25), (9.45, .12)]
f = lambda m: 440 * 2 ** ((m - 69) / 12)
music, fx = np.zeros((N, 2)), np.zeros((N, 2))
def lp(x, c):
    X = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR); g = 1 / np.sqrt(1 + (q / c) ** 4); return np.fft.irfft((X.T * g).T, len(x), axis=0)
hp = lambda x, c: x - lp(x, c)
def add(bus, s, t, g=1, pan=0):
    i = int(round(t * SR)); k = min(N - i, len(s))
    if k > 0: bus[i:i + k, 0] += g * s[:k] * np.sqrt((1 - pan) / 2) * 1.41; bus[i:i + k, 1] += g * s[:k] * np.sqrt((1 + pan) / 2) * 1.41
E = lambda d: np.arange(int(d * SR)) / SR
def ep(m, d, br=.8):                                   # electric piano
    e = E(d); return (np.sin(2 * np.pi * f(m) * e + br * np.exp(-e * 4) * np.sin(2 * np.pi * f(m) * 2 * e)) + .18 * np.exp(-e * 9) * np.sin(2 * np.pi * f(m) * 7 * e)) * np.exp(-e * 1.6) * np.minimum(1, e / .004) * np.minimum(1, (d - e) / .05)
def kick(p=1.): e = E(.4); return (np.sin(2 * np.pi * (46 * e + 5.5 * (1 - np.exp(-e * 38)))) + .35 * np.sin(2 * np.pi * 210 * e) * np.exp(-e * 45)) * np.exp(-e * 9) * np.minimum(1, e / .002) * p
def noise(d, lo, hi, k): e = E(d); return hp(lp(r.normal(0, 1, len(e)), hi), lo) * np.exp(-e * k) * np.minimum(1, e / .001)
def thock(p): e = E(.16); return (np.sin(2 * np.pi * (330 * e - 260 * e * e)) * np.exp(-e * 38) + .5 * np.sin(2 * np.pi * 820 * e) * np.exp(-e * 90)) * np.minimum(1, e / .0008) * p + noise(.16, 900, 4200, 70) * .35 * p   # a padel ball
# the needle: surface noise from the start, the drop at 1.8
ck = np.zeros(N); ix = r.integers(0, N, 150); ck[ix] = r.uniform(-1, 1, len(ix)); ck = lp(ck, 6000) * 1.4 + hp(lp(r.normal(0, 1, N), 5000), 700) * .012
on = np.clip((T - 1.78) / .03, 0, 1); fx += (ck * on * (1 - .6 * np.clip((T - 3) / 2, 0, 1)))[:, None]
add(fx, noise(.22, 200, 2600, 22), 1.8, .5); add(fx, np.sin(2 * np.pi * 95 * E(.25)) * np.exp(-E(.25) * 16), 1.8, .35)
e = E(1.7); add(fx, lp(r.normal(0, 1, len(e)), 500) * (e / 1.7) ** 2 * .10, .1, 1)      # the arm coming down
# the groove: Am9 F Cmaj9 G, bass and brushes; starts when the needle lands, thin until the speaker
CH = [[57, 64, 67, 71], [53, 60, 64, 69], [55, 60, 64, 71], [55, 62, 65, 71]]; BS = [45, 41, 48, 43]
for b in range(3, 19):
    t = b * B; c = (b // 4) % 4; full = t >= 2.4 - .01; end = t >= 8.4 - .01
    if b % 4 == 0 or b == 3:
        for i, m in enumerate(CH[c]): add(music, ep(m, 2.6), t + i * .012, .13 if full else .07, -.4 + .27 * i)
    if full and b % 4 == 2: [add(music, ep(m, 1.0), t + B * .5, .075, .35 - .2 * i) for i, m in enumerate(CH[c][1:])]
    if full and not end or b in (14, 16):
        e = E(.55); bs = (np.sin(2 * np.pi * f(BS[c]) * e) + .45 * np.sin(4 * np.pi * f(BS[c]) * e) + .2 * np.sin(6 * np.pi * f(BS[c]) * e)) * np.exp(-e * 4) * np.minimum(1, e / .006)
        add(music, bs, t, .26); add(music, bs[: len(bs) // 2], t + B * .75, .15)
    if full and t < 8.0:
        add(music, kick(), t, .34)
        for k in (.5,): add(music, noise(.08, 5000, 11000, 55), t + k * B, .11, .3)
        if b % 2: add(music, noise(.16, 700, 4200, 26), t, .15, -.1)
for i, t in enumerate(SPK): add(fx, thock(1), t, .42, 0); add(fx, kick(1), t, .32)
SC = [57, 60, 62, 64, 67, 69, 72, 74, 76, 81]           # A minor pentatonic, up one step a letter
for i, t in enumerate(LET): p = -.7 + 1.4 * i / 9; add(fx, thock(1), t, .30, p); add(fx, ep(SC[i], 1.1, 1.3), t, .23 + .008 * i, p * .6)
for t, p in REC: add(fx, thock(p), t, .5)
add(fx, kick(1), 8.4, .5); [add(music, ep(m, 3.0, .5), 8.4 + i * .02, .17, -.4 + .2 * i) for i, m in enumerate((45, 57, 64, 67, 71))]
[add(music, ep(m, 1.9, .4), 9.6 + i * .06, .10, .4 - .3 * i) for i, m in enumerate((76, 72, 81))]
bus = music + fx; ro = np.stack([np.convolve(bus[:, c], np.exp(-E(.9) * 6) * r.normal(0, 1, int(.9 * SR)) * .012, "full")[:N] if False else np.fft.irfft(np.fft.rfft(bus[:, c], 2 * N) * np.fft.rfft(np.exp(-E(1.1) * 5) * r.normal(0, 1, int(1.1 * SR)), 2 * N))[:N] * .010 for c in (0, 1)], 1)
mix = lp(bus, 9000) + hp(lp(ro, 5000), 250); mix = mix - .55 * lp(mix, 150); mix *= np.minimum(1, (D - T) / 1.1)[:, None]
mix = np.tanh(mix * 1.15); mix *= 10 ** (-17.5 / 20) / np.sqrt(np.mean(mix ** 2)); mix *= min(1, .84 / np.abs(mix).max())
m = mix.mean(1); P = np.abs(np.fft.rfft(m)) ** 2; q = np.fft.rfftfreq(N, 1 / SR); mid = P[(q > 250) & (q < 4000)].sum() / P.sum(); print("phone share %.2f" % mid, "peak %.2f" % np.abs(mix).max(), "rms/s", [round(20 * np.log10(np.sqrt(np.mean(m[i * SR:(i + 1) * SR] ** 2)) + 1e-6)) for i in range(11)]); assert mid > .4
w = wave.open(os.path.join(SP, "film3d.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes()); w.close()
