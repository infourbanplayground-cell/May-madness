def mix(out):
    """Mixkit 76 "movie trailer": its first drums are the first player; its loudest bars are the duel; the power cut stops it dead, two seconds of almost nothing, and its last big hits bring the lamps back."""
    SR = 48000; SN = f"{WK}/../v9/snd/"; ld = lambda p, af="": np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-af", f"aresample={SR}" + af, "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).copy()
    N = int(END * SR); mu = ld(f"{WK}/../mus/76.mp3"); x = np.zeros((N, 2), np.float64); G0 = 20.62; F = int(.03 * SR)
    def seg(b0, b1, m0, fi=F, fo=F):
        a, e = int(B(b0) * SR) - F, min(N, int(B(b1) * SR) + F); q = mu[int(m0 * SR) - F:][:e - max(a, 0) if a >= 0 else e].astype(np.float64); a = max(a, 0); n = len(q); w = np.ones(n); w[:fi] *= np.linspace(0, 1, fi); w[-fo:] *= np.linspace(1, 0, fo); x[a:a + n] += q * w[:, None]
    seg(0, 28, G0 - B(4)); seg(28, 42, G0 + B(40)); t = np.arange(N) / SR; cut = B(42) - .10; x *= (1 - ss((t - cut) / .05))[:, None]
    tail = x[int((cut - .5) * SR):int(cut * SR)][::-1] * np.exp(-np.arange(int(cut * SR) - int((cut - .5) * SR)) / (.10 * SR))[:, None] * .30; i = int(cut * SR); x[i:i + len(tail)] += tail      # the room, for a moment
    seg(46, 54, 91.43)
    def hit(p, r, v, at):
        q = ld(SN + p, f",asetrate={int(SR * r)},aresample={SR},lowpass=f=3200,aecho=.8:.6:90|170:.3|.2"); e = np.abs(q).max(1); q = q[max(0, int(np.argmax(e > .12 * e.max())) - 60):]; q = q / (np.sqrt((q[:SR // 5] ** 2).mean()) + 1e-6) * v; i = int(at * SR); n = min(len(q), N - i); x[i:i + n] += q[:n]
    hit("imp/metal_slam_01.ogg", .50, .16, cut); hit("imp/metal_close_01.ogg", .66, .05, B(42) + .60)
    x *= (np.clip(t / .3, 0, 1) * (1 - ss((t - END + .7) / .65)))[:, None]
    raw = f"{WK}/raw-duel.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu)
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{DST}/%04d.jpg", "-i", raw, "-af", f"volume={-14.5 - lu:.2f}dB,alimiter=limit=0.82:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "10M", "-bufsize", "18M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out])
