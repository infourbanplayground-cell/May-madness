"""HEADLINERS artist portraits, made by OpenAI's image model from ONE phone photo.
  python3.13 ops/headliners-ai.py <photo> <out dir> <night,night|all> [quality]
The key is held by the environment (network secret for api.openai.com), never here.
Crop the photo to the player first. ADULTS ONLY, and ask the player before sending their photo.
The results show the secret genres: private until each night's reveal. Type is set by us, not the model."""
import sys, os, json, base64, subprocess, time
from concurrent.futures import ThreadPoolExecutor

KEEP = ("Edit this photo of a real person into a professional music artist portrait. It must be unmistakably the SAME man: "
 "keep his exact facial features, face shape, eyes, eyebrows, nose, mouth, facial hair, natural skin tone, age and body build. "
 "Do not beautify, slim, age or reshape him, and keep real skin texture with pores. ")
END = (" Vertical 4:5 frame, head fully in frame, clear quieter space in the lowest fifth for a title. "
 "It must look like a real photograph by a top magazine portrait photographer: believable light, natural fabric, restrained and grown up. "
 "Not a costume, not a cartoon, not an illustration, no neon glow, no sparkles, no plastic skin. "
 "No text, no letters, no logos, no brand marks, no watermark, no other people, no alcohol, no cigarettes.")
N = {
 1: "Rock band frontman between songs. Black and white 35mm film. Longer, wild, natural curly hair past his jaw, a little damp, partly falling over his forehead. Worn black leather jacket over a plain black t-shirt. He looks slightly down at the lens, serious and unbothered. One hard stage light from the side and thin haze behind, everything else falls to black. Waist up, a microphone stand in his hand.",
 2: "1970s disco singer. Fuller rounded natural curls. Deep burgundy velvet jacket over a cream open-collar shirt. Soft mirror-ball flecks of light drifting on a dark oxblood wall and lightly across his shoulder. Warm tungsten light, medium-format colour film, relaxed half smile, body turned three-quarters.",
 3: "Hip-hop album cover. His own short curls, neat. Heavy oversized black wool coat over a plain black hoodie, one simple thin gold chain. Shot from low down looking up, against a bare concrete wall in late golden sun with one hard shadow. Calm, direct stare, hands in pockets.",
 4: "Khaliji singer's album portrait. He wears an immaculate white Omani dishdasha with its small tassel at the collar, and a finely embroidered Omani kumma cap. Seated, holding a beautifully made wooden oud naturally. Late sun through a carved wooden lattice makes a geometric shadow pattern across a plaster wall and his shoulder, never hiding his face. Dignified, quiet, warm sand and deep teal tones.",
 5: "Electronic music producer. Hair pushed back. Minimal black technical jacket with a high collar. Dark room, one large soft cold green-white panel from the side, long-exposure light trail behind him while his face stays perfectly sharp. Precise, cool, minimal.",
 6: "Jazz record sleeve. Dark navy suit, open white shirt, no tie. He sits at a small table in a dim club holding a trumpet at rest, eyes off to the side, thoughtful. One lamp from above, deep blue shadows, fine grain, late 1950s studio photography.",
 7: "Modern pop star magazine cover. Styled curls with a little volume. Crisp oversized pale pink suit with a white t-shirt, on a seamless saturated pink backdrop. Clean direct flash with a sharp small shadow, confident slight smile, leaning towards the camera.",
 8: "Funk bandleader. Big round natural curly hair. Burnt orange suede jacket over a brown patterned wide-collar shirt. Orange wall, low hard sun, his large shadow beside him, holding a bass guitar low. Mid-laugh, loose and easy, 1970s colour film.",
 9: "Stadium headliner seen from the stage side. Black sleeveless top, damp curls. Huge white stadium lights behind him through haze make a bright rim on his hair and shoulders, enough soft front light to see his face clearly. Looking out past the camera, just finished the show, awe rather than pose.",
 10: "Final encore portrait. Black tuxedo jacket, white shirt open at the collar, undone bow tie. Silver-grey theatre curtain behind him, single soft spotlight, black and white with a faint silver tone. Tired, satisfied, looking straight into the lens.",
}
def run(n, photo, out, q):
    dst = f"{out}/ai-{n}.png"
    t = time.time()
    r = subprocess.run(["curl", "-s", "-m", "560", "https://api.openai.com/v1/images/edits",
        "-F", "model=gpt-image-2.6-sunburst", "-F", f"image[]=@{photo}", "-F", "size=1632x2048", "-F", f"quality={q}",
        "--form-string", "prompt=" + KEEP + N[n] + END], capture_output=True, text=True)
    try: d = json.loads(r.stdout)
    except Exception: return f"night {n}: no answer (curl {r.returncode}) {r.stdout[:200]}"
    if "data" not in d: return f"night {n}: {json.dumps(d.get('error', d))[:400]}"
    open(dst, "wb").write(base64.b64decode(d["data"][0]["b64_json"]))
    return f"night {n}: {dst} {time.time()-t:.0f}s {d.get('usage')}"
if __name__ == "__main__":
    photo, out, which = sys.argv[1:4]; q = sys.argv[4] if len(sys.argv) > 4 else "high"
    os.makedirs(out, exist_ok=True)
    ns = list(N) if which == "all" else [int(x) for x in which.split(",")]
    with ThreadPoolExecutor(5) as ex:
        for m in ex.map(lambda n: run(n, photo, out, q), ns): print(m, flush=True)
