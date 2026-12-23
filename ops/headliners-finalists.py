"""HEADLINERS: the finalists' portraits and the champions' album cover, from the photos taken on /photos/.
  python3.13 ops/headliners-finalists.py            every decided night with something still to make
  python3.13 ops/headliners-finalists.py 3          one night
  python3.13 ops/headliners-finalists.py publish 3  put night 3's pictures in the app (AFTER the owner has seen them)
Out: brand/headliners/nights/nNN/<player id>.jpg (1080x1350) and album.jpg (1080x1080), and names.json.
What exists is never made (or paid for) twice; delete a file to redo it. FAKE=<picture> stands in for the paid model.
STATE=<file> RAW=<dir> work offline. Only a night whose final is DECIDED is touched, so no secret genre is ever early."""
import sys, os, io, json, base64, subprocess, importlib, urllib.request
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE + "/ops")
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps
A = importlib.import_module("headliners-ai"); T = json.load(open(HERE + "/headliners-season.json"))
WEB = "/var/www/headliners.urbanpadel.om/public"; RAW = "/opt/headliners-art/raw"
PAIR = ("The two attached photos are two different real men who are a duo. Make ONE square album cover photograph with BOTH of them together, side by side, equal in importance. "
 "Each must be unmistakably himself: keep each man's exact facial features, face shape, facial hair, natural skin tone, age and build, and do not blend or swap their faces. "
 "Do not beautify them; keep real skin texture. Both wear and share the world described here, written for one man: ")
PEND = (" Square 1:1 frame, both heads fully in frame in the upper two thirds, the lowest quarter quiet and dark enough for a painted title. A real photograph, believable light, grown up. "
 "Exactly two people. Not a costume, not a cartoon, no neon glow. No text, letters, logos, brand marks or watermark, no alcohol, no cigarettes.")
def ssh(c): return subprocess.run(["ssh", "-o", "ConnectTimeout=20", "urbanpadel", c], capture_output=True, check=True).stdout
def raw(pid):
    try:
        b = open(f'{os.environ["RAW"]}/{pid}.jpg', "rb").read() if os.environ.get("RAW") else ssh(f"cat {RAW}/{pid}.jpg")
    except Exception: return None
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert("RGB"); im.thumbnail((1600, 1600)); o = io.BytesIO(); im.save(o, "JPEG", quality=92)   # re-encoded: no location data leaves
    return "data:image/jpeg;base64," + base64.b64encode(o.getvalue()).decode()
def make(prompt, uris, ratio, size, dst):
    if os.path.exists(dst): return "kept", dst
    if os.environ.get("FAKE"): b = open(os.environ["FAKE"], "rb").read()
    else:
        r = subprocess.run(["curl", "-s", "-m", "400", "https://fal.run/fal-ai/nano-banana-pro/edit", "-H", "Content-Type: application/json", "--data-binary", "@-"], text=True, capture_output=True,
            input=json.dumps({"prompt": prompt, "image_urls": uris, "num_images": 1, "output_format": "png", "sync_mode": True, "resolution": "2K", "aspect_ratio": ratio}))
        try: u = json.loads(r.stdout)["images"][0]["url"]
        except Exception: return "FAILED", f"{os.path.basename(dst)}: {r.stdout[:220] or 'no answer'}"
        b = base64.b64decode(u.split(",", 1)[1]) if u.startswith("data:") else urllib.request.urlopen(u, timeout=120).read()
    im = ImageOps.fit(Image.open(io.BytesIO(b)).convert("RGB"), size, Image.LANCZOS, centering=(.5, .3)); im.save(dst + ".tmp", "JPEG", quality=90); os.replace(dst + ".tmp", dst); return "made", dst
def main(a):
    pub = a[:1] == ["publish"]; only = int(a[-1]) if a and a[-1].isdigit() else None
    if pub and not only: sys.exit("publish which night?")
    st = json.load(open(os.environ["STATE"])) if os.environ.get("STATE") else json.loads(ssh("curl -s localhost:3014/state")); st = st.get("state", st)
    name = {p["id"]: p["name"] for p in st["players"]}; bad = 0; seen = 0
    for i, date in enumerate(T["nights"], 1):
        if only and i != only: continue
        s = next((x for x in st.get("sessions", []) if x["date"] == date), None); f = ((s or {}).get("bracket") or {}).get("final") or {}
        if not f.get("winner"):
            if only: sys.exit(f"night {i}: the final has not been decided")
            continue
        seen += 1; team = {t["id"]: [t["p1Id"], t["p2Id"]] for t in s["teams"]}; w, l = (f["team1Id"], f["team2Id"]) if f["winner"] == "team1" else (f["team2Id"], f["team1Id"])
        win, lose = team[w], team[l]; D = f"{HERE}/brand/headliners/nights/n{i:02d}"; os.makedirs(D, exist_ok=True)
        if pub:
            fs = [(f"{D}/{p}.jpg", f"{WEB}/loot/ep{i:02d}-{p}.jpg") for p in win + lose] + [(f"{D}/album.jpg", f"{WEB}/lineup/ep{i:02d}-champions.jpg")]
            for x, y in fs:
                if not os.path.exists(x): print("not made yet:", os.path.basename(x)); continue
                ssh(f"[ ! -f {y} ] || cp -p {y} /opt/headliners-art/history/$(basename {y}).$(date +%s).replaced.jpg"); subprocess.run(["scp", "-q", x, f"urbanpadel:{y}.tmp"], check=True); ssh(f"chmod 644 {y}.tmp && mv {y}.tmp {y}"); print("in the app:", os.path.basename(y))
            continue
        json.dump({"night": i, "champions": [name.get(p, p) for p in win], "finalists": [name.get(p, p) for p in lose], "files": {f"{p}.jpg": name.get(p, p) for p in win + lose}}, open(D + "/names.json", "w"), ensure_ascii=False, indent=1)
        need = [p for p in win + lose if not os.path.exists(f"{D}/{p}.jpg")]; alb = not os.path.exists(D + "/album.jpg"); R = {p: raw(p) for p in set(need) | set(win if alb else [])}
        jobs = [(A.KEEP + A.N[i] + A.END, [R[p]], "4:5", (1080, 1350), f"{D}/{p}.jpg") for p in need if R[p]]
        if alb and all(R[p] for p in win): jobs.append((PAIR + A.N[i] + PEND, [R[p] for p in win], "1:1", (1080, 1080), D + "/album.jpg"))
        for p in need:
            if not R[p]: print(f"night {i}: NO PHOTO of {name.get(p, p)} (headliners.urbanpadel.om/photos/)")
        with ThreadPoolExecutor(3) as ex:
            for k, m in ex.map(lambda j: make(*j), jobs): bad += k == "FAILED"; print(f"night {i}: {k} {m}")
        if not jobs and not any(not R[p] for p in need): print(f"night {i}: complete")
    if not seen: print("NOTHING TO DO: no final decided yet")
    sys.exit(1 if bad else 0)
if __name__ == "__main__": main(sys.argv[1:])
