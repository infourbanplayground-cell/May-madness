# -*- coding: utf-8 -*-
"""Sound for the two-fuses film (EP.07), all synthesised, 120 bpm. Soft: a clock, a low pulse, warm chords that climb a step
each night, and what you SEE: each fuse catching, each gate passing, the overtake, the stop, the vault.  python3.13 ..."""
import wave
import numpy as np
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"; SR = 48000; D = 14.0; N = int(SR * D); T = np.arange(N) / SR; r = np.random.default_rng(7); bus = np.zeros((N, 2)); fx = np.zeros((N, 2))
f = lambda m: 440 * 2 ** ((m - 69) / 12); E = lambda s: np.arange(int(s * SR)) / SR
def band(x, lo, hi): F = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR); w = 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(F * (w[:, None] if x.ndim > 1 else w), len(x), axis=0)
def add(b, x, t, g=1., p=0.): i = int(t * SR); x = x[:N - i]; b[i:i + len(x), 0] += x * g * np.sqrt((1 - p) / 2) * 1.414; b[i:i + len(x), 1] += x * g * np.sqrt((1 + p) / 2) * 1.414
def pluck(m, s=1.2): e = E(s); return sum(np.sin(2 * np.pi * f(m) * k * e) * np.exp(-e * (3.2 + 2.2 * k)) / k ** 1.5 for k in (1, 2, 3, 4)) * np.minimum(1, e / .004)
def pad(ms, s): e = E(s); return band(sum(np.sin(2 * np.pi * f(m) * (1 + d) * e + k) + .4 * np.sin(4 * np.pi * f(m) * (1 + d) * e) for m in ms for k, d in enumerate((-.0025, .0025))), 150, 2400) * np.sin(np.pi * np.minimum(1, e / s)) ** .6 / len(ms)
def thud(s=.5): e = E(s); return np.sin(2 * np.pi * (52 * e + 26 * (1 - np.exp(-e * 24)) / 9)) * np.exp(-e * 8) + band(r.normal(0, 1, len(e)), 200, 900) * np.exp(-e * 40) * .5
def whoosh(s=.7): e = E(s); u = e / s; return band(r.normal(0, 1, len(e)), 350, 2600) * np.sin(np.pi * u ** 1.5) ** 2
def tick(k=1): e = E(.05); return np.sin(2 * np.pi * 1750 * k * e) * np.exp(-e * 130) + .5 * np.sin(2 * np.pi * 900 * k * e) * np.exp(-e * 90)
# the fuses: hiss with crackle, one a side, following the race
nz = band(r.normal(0, 1, N), 1400, 6000); cr = np.zeros(N); cr[r.integers(0, N, 900)] = r.normal(0, 1, 900); cr = band(np.convolve(cr, np.exp(-E(.006) * 700), "same"), 900, 5500) * 9
for t0, p in ((.5, -.45), (1.0, .45)):
    g = ((T > t0) & (T < 10.42)) * (1 + 2.2 * np.exp(-np.maximum(0, T - t0) * 5)) * np.where(T > 10, 1 + 2.4 * (T - 10), 1) * np.where((T > 6.7) & (T < 8.4), .6, 1); x = (nz * .055 + np.roll(cr, int(p * 9999)) * .10) * g; add(fx, x, 0, .55, p); add(fx, whoosh(.45), t0 - .05, .30, p); add(fx, thud(.3), t0, .25, p)
# music: A minor climbing; the clock never stops until the vault does
CH = [(57, 64, 69, 72), (53, 60, 69, 72), (55, 62, 67, 71), (57, 64, 72, 76), (60, 67, 72, 76)]; BS = [45, 41, 43, 45, 48]
for i, t in enumerate((1.5, 2.5, 3.5, 4.5, 5.5)):
    add(bus, pad(CH[i], 1.5), t - .1, .22 + .02 * i); add(fx, whoosh(), t + .28, .16 + .02 * i, .5 * (-1) ** i); add(bus, thud(), t, .5)
    for k in range(4):
        e = E(.3); add(bus, (np.sin(2 * np.pi * f(BS[i]) * e) + .6 * np.sin(4 * np.pi * f(BS[i]) * e) + .3 * np.sin(6 * np.pi * f(BS[i]) * e)) * np.exp(-e * 9) * np.minimum(1, e / .005), t + k * .25, .20)
        add(bus, pluck(CH[i][(k * 2 + i) % 4] + 12, .8), t + k * .25, .10 + .01 * i, .5 - .33 * k)
for k in range(3, 41): add(fx, tick(1 if k % 2 else .8), k * .25 if k >= 6 else k * .5 - .5, .085 if k < 26 else .13, .2 * (-1) ** k)
add(bus, pad((53, 60, 65, 69), 2.3), 6.4, .30); [add(bus, thud(.35), 6.5 + k * .5, .28) for k in range(4)]                       # the overtake: heartbeat
[add(bus, pluck(m, 1.5), 7.5 + i * .125, .15, -.3 + .2 * i) for i, m in enumerate((72, 76, 79, 81))]
[(add(bus, thud(), t, .7), add(bus, pluck(m, 2), t, .22, p), add(bus, pluck(m + 7, 2), t, .12, -p)) for t, m, p in ((8.5, 57, -.3), (9.0, 55, .3))]; add(bus, pad((52, 59, 64, 68), 2.0), 8.5, .24)
u = E(.45); add(fx, band(r.normal(0, 1, len(u)), 500, 3500) * (u / .45) ** 3, 10.0, .5)                                              # the dash, then a breath of nothing
S0 = 10.5; e = E(3.2); add(fx, thud(1.2), S0, 1.5); add(fx, band(r.normal(0, 1, len(e)), 90, 1500) * np.exp(-e * 3.2), S0, .62); add(fx, band(r.normal(0, 1, len(e)), 800, 4500) * np.exp(-e * 6), S0, .26)
[add(fx, np.sin(2 * np.pi * h * e) * np.exp(-e * (2 + h / 700)), S0 + .02, .055, .3) for h in (311, 523, 837, 1190)]                    # the door rings
add(bus, pad((57, 60, 64, 69, 76), 3.6), S0 + .15, .46); [add(bus, pluck(m, 2.4), S0 + .5 + i * .25, .20, -.4 + .16 * i) for i, m in enumerate((69, 72, 76, 81, 84, 88))]; [add(bus, thud(), S0 + 1 + k, .4) for k in range(3)]
mix = bus + fx; ir = np.exp(-E(1.4) * 4) * r.normal(0, 1, int(1.4 * SR)); ro = np.stack([np.fft.irfft(np.fft.rfft(mix[:, c], 2 * N) * np.fft.rfft(np.roll(ir, c * 311), 2 * N))[:N] * .011 for c in (0, 1)], 1); gate = np.where((T > 10.44) & (T < 10.5), .02, 1)[:, None]
mix = (mix + band(ro, 250, 4500)) * gate; mix = mix - .5 * band(mix, 1, 140); mix *= np.minimum(1, (D - T) / .9)[:, None]; mix = np.tanh(mix * 1.1); mix *= 10 ** (-17.5 / 20) / np.sqrt(np.mean(mix ** 2)); mix = np.tanh(mix / .86) * .86
P = np.abs(np.fft.rfft(mix.mean(1))) ** 2; q = np.fft.rfftfreq(N, 1 / SR); print("phone share", round(P[(q > 300)].sum() / P.sum(), 2), "peak", round(np.abs(mix).max(), 2), "rms/s", [round(20 * np.log10(np.sqrt(np.mean(mix[int(a * SR):int((a + 1) * SR)] ** 2)) + 1e-9), 1) for a in range(14)])
w = wave.open(SP + "/fuse.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes()); w.close()
