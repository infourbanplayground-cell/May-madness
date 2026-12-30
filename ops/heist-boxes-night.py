#!/usr/bin/env python3
"""Waits for the next stage of tonight's draw and makes its film: groups, qf, semi1, semi2, final. Stops after each one it makes (so somebody can look at it and send it); run it again for the next.
python3 ops/heist-boxes-night.py <scratch> [stage ...]       STATE=<file> = read a saved night instead of the live app; DEMO=<date> as in heist-boxes.py.   Reads /state only."""
import json, os, subprocess, sys, time, urllib.request
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; SC = sys.argv[1]; WANT = sys.argv[2:] or ["groups", "qf", "semi1", "semi2", "final"]; DAY = os.environ.get("DEMO", "2026-12-30"); OUT = R + "brand/heist/nights/ep09/tonight" if DAY == "2026-12-30" else f"{SC}/bx/demo"; os.makedirs(OUT, exist_ok=True)
CR = {"groups": "Clenched Teeth", "qf": "RetroFuture Clean", "semi1": "Covert Affair", "semi2": "Covert Affair", "final": "Undaunted"}; HEAD = dict(groups="Eight nights. Eight crews. One door left. 💥", qf="Eight boxes left. 🔐", semi1="Semi-final 1. Winner plays the final.", semi2="Semi-final 2. Winner plays the final.", final="The final. Last two boxes. 🏆")
def get():
    if os.environ.get("STATE"): return json.load(open(os.environ["STATE"]))
    return json.loads(urllib.request.urlopen(urllib.request.Request("https://heist.urbanpadel.om/state", headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}), timeout=25).read())
def ready(s):
    """stage -> what it is made of; a stage whose teams are not all known is left out"""
    r = {}; T = {t["id"]: t for t in s["teams"]}; ok = lambda m: m and m.get("team1Id") in T and m.get("team2Id") in T; b = s.get("bracket") or {}; g = {}
    for t in s["teams"]: g.setdefault(t.get("group"), []).append((t["id"], t.get("p1Id"), t.get("p2Id")))
    if len(s["teams"]) == 16 and set(g) == set("ABCD") and all(len(v) == 4 and all(all(x) for x in v) for v in g.values()): r["groups"] = g
    q = b.get("qf") or []
    if len(q) == 4 and all(map(ok, q)): r["qf"] = [(m["team1Id"], m["team2Id"]) for m in q]
    for m in b.get("sf") or []:
        if ok(m): r[f"semi{m.get('slot', 1)}"] = (m["team1Id"], m["team2Id"])
    if ok(b.get("final")): r["final"] = (b["final"]["team1Id"], b["final"]["team2Id"])
    return r
seen = {}
while True:
    try: d = get()
    except Exception as e: print("no answer", e, flush=True); time.sleep(20); continue
    d = d.get("state", d); s = next(x for x in d["sessions"] if x["date"] == DAY); r = ready(s); P = {p["id"]: p["name"].strip() for p in d["players"]}; T = {t["id"]: t for t in s["teams"]}
    for k in WANT:
        if k not in r or os.path.exists(f"{OUT}/ep09-{k}.mp4"): continue
        if seen.get(k, ("",))[0] != str(r[k]): seen[k] = (str(r[k]), time.time())
        elif time.time() - seen[k][1] >= (float(os.environ.get("STILL", 420)) if k == "groups" else 0):      # the draw is shuffled for a while: wait until it has stood still for seven minutes
            f = f"{SC}/bx/state-{k}.json"; json.dump(d, open(f, "w")); ids = [i for t in s["teams"] for i in (t["p1Id"], t["p2Id"])]
            for i in ids:      # a portrait uploaded today: fetch it, cut it out
                c, p = f"{SC}/g8/cut/{i}.png", f"{SC}/portraits/{i}.jpg"
                if os.path.exists(c): continue
                try: a = urllib.request.urlopen(urllib.request.Request(f"https://heist.urbanpadel.om/players/{i}.jpg", headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read(); assert a[:2] == b"\xff\xd8"; open(p, "wb").write(a); subprocess.run([sys.executable, R + "ops/heist-cutouts.py", f"{SC}/isnet.onnx", f"{SC}/portraits", f"{SC}/g8/cut", i], check=True)
                except Exception as e: print("no portrait:", P.get(i), e, flush=True)
            tmp = f"{OUT}/ep09-{k}.mp4.part.mp4"; cmd = ["ops/heist-bang.py", f"{SC}/g8", f, f"{SC}/bx", f"{SC}/bg", tmp] if k == "groups" else ["ops/heist-qf-rows.py", f"{SC}/g8", f, f"{SC}/bx", tmp] if k == "qf" else ["ops/heist-decider.py" if k == "final" else "ops/heist-ko-rows.py", f"{SC}/g8", f, f"{SC}/bx", k, tmp]      # the groups are THE BANG (owner: "go out with a bang")
            subprocess.run([sys.executable, R + cmd[0]] + cmd[1:], check=True, env=dict(os.environ, TABLE=f"{SC}/st.json", SFX=f"{SC}/v9/snd/imp/metal_slam_01.ogg")); os.replace(f"{OUT}/ep09-{k}.mp4.part.mp4", f"{OUT}/ep09-{k}.mp4")
            nm = lambda t: f"{P[T[t]['p1Id']]} & {P[T[t]['p2Id']]}"; L = [HEAD[k], ""]
            if k == "groups": [L.extend([f"Group {g}"] + [nm(x[0]) for x in r[k][g]] + [""]) for g in "ABCD"]
            elif k == "qf": L += [f"QF{n + 1}  {nm(a)} v {nm(b)}" for n, (a, b) in enumerate(r[k])] + [""]
            else: L += [f"{nm(r[k][0])} v {nm(r[k][1])}", ""]
            L += ["The Big Score. Last night, double points.", "Live now at Urban Playground, Al Hail North", "heist.urbanpadel.om", "", *([] if k == "final" else [f'Music: "{CR[k]}" Kevin MacLeod (incompetech.com), CC BY 4.0', ""]), "#MuscatHeist #UrbanPlayground #Padel #Muscat"]; open(f"{OUT}/{k.upper()}-CAPTION.txt", "w").write("\n".join(L) + "\n"); print("MADE", k, f"{OUT}/ep09-{k}.mp4"); sys.exit(0)
    if os.environ.get("STATE"): (print("nothing ready"), sys.exit(1)) if not any(k in r for k in WANT) else None
    time.sleep(5 if os.environ.get("STATE") else 45)
