def mix(out):
    """Mixkit 695: its lift is the first lamp. It sinks a step with every lamp that goes out, is almost silent under the one that stays, and lifts again when they all return."""
    SR = 48000; SN = f"{WK}/../v9/snd/"; ld = lambda p, af="": np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", p, "-af", f"aresample={SR}" + af, "-ac", "2", "-f", "f32le", "-"], stdout=-1, check=True).stdout, f32).reshape(-1, 2).copy()
    N = int(END * SR); t = np.arange(N) / SR; ON, OFF, BACK = B(8), 36, B(46); a = int((LIFT - ON) * SR); mu = ld(f"{WK}/../mus/695.mp3"); m = mu[a:a + N].copy(); j = int(BACK * SR); m[j:] = mu[int(LIFT * SR):][:N - j]; g = np.clip(t / .5, 0, 1) * (1 - ss((t - END + 1.1) / 1.05)); d = np.ones(N)
    for k, v in enumerate((.72, .50, .33, .20, .06)): d = d * (1 - ss((t - B(OFF + k) - .28) / .12)) + v * ss((t - B(OFF + k) - .28) / .12)
    q = ss((t - BACK + .02) / .02); x = m * (g * (d * (1 - q) + q))[:, None]
    def hit(p, r, v, at):
        q = ld(SN + p, f",asetrate={int(SR * r)},aresample={SR},lowpass=f=3800,aecho=.8:.6:80|150:.25|.15"); e = np.abs(q).max(1); q = q[max(0, int(np.argmax(e > .12 * e.max())) - 60):]; q = q / (np.sqrt((q[:SR // 5] ** 2).mean()) + 1e-6) * v; i = int(at * SR); n = min(len(q), N - i); x[i:i + n] += q[:n]
    hit("imp/metal_close_01.ogg", .7, .05, B(6) + .05); hit("imp/metal_slam_01.ogg", .6, .09, ON)
    for k, v in enumerate((.045, .05, .055, .06, .10)): hit("imp/metal_close_01.ogg", .72 - .03 * k, v, B(OFF + k) + .30)
    hit("imp/metal_slam_01.ogg", .55, .09, BACK)
    raw = f"{WK}/raw-turn.wav"; subprocess.run(["ffmpeg", "-y", "-v", "0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=x.astype(f32).tobytes(), check=True); run = lambda c: subprocess.run(c, check=True, capture_output=True, text=True).stderr; lu = float(run(["ffmpeg", "-i", raw, "-af", "ebur128", "-f", "null", "-"]).rsplit("I:", 1)[1].split("LUFS")[0]); print("raw", lu)
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{DST}/%04d.jpg", "-i", raw, "-af", f"volume={-15 - lu:.2f}dB,alimiter=limit=0.80:level=false", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "9M", "-bufsize", "16M", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", out])
