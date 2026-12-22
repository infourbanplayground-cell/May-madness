# -*- coding: utf-8 -*-
"""The 3D teaser's finish: upscale, grade, bloom, grain, the title, the sound.
  python3.13 ops/headliners-film3d-finish.py <frames dir> <out.mp4> [step]"""
import glob, os, subprocess, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 24; WT = (240, 242, 245)
SEC = os.path.join(SP, "fam600.ttf")
if not os.path.exists(SEC):
    from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont
    F = TTFont(glob.glob(HERE + "/brand/headliners/fonts/FamiljenGrotesk*.woff2")[0]); F = instantiateVariableFont(F, {"wght": 650}) if "fvar" in F else F; F.flavor = None; F.save(SEC)
A, B_ = ImageFont.truetype(SP + "/anton.ttf", 262), ImageFont.truetype(SEC, 52)
yy, xx = np.mgrid[0:H, 0:W]; VIG = 1 - .26 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .5) ** 2 * 1.5), 0, 1)[..., None]
out = lambda v: 1 - (1 - max(0, min(1, v))) ** 3


_l = Image.open(HERE + "/brand/national/up-logo-national.png").convert("RGBA"); _l = _l.crop(_l.getchannel("A").getbbox()); LOGO = _l.resize((round(_l.width * 168 / _l.height), 168), Image.LANCZOS)      # the club's mark, white
C_ = ImageFont.truetype(SEC, 58)


def title(t):
    """"Urban Playground presents" over the needle; at the end the club's mark, TURN IT UP, the date."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if .25 <= t < 2.4: k = out((t - .25) / .5); d.text((W / 2, 300), "Urban Playground presents", font=C_, fill=WT + (int(255 * k),), anchor="ma")
    if t >= 9.0:
        k = out((t - 9.0) / .22); d.text((W / 2, 508 - 14 * (1 - k)), "TURN IT UP", font=A.font_variant(size=int(196 * (1.22 - .22 * k))), fill=WT + (int(255 * min(1, .25 + k)),), anchor="mm")
        l = LOGO.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * out((t - 9.0) / .4)))); im.alpha_composite(l, ((W - l.width) // 2, 222))
    if t >= 9.6: k = out((t - 9.6) / .35); d.text((W / 2, 626 + 24 * (1 - k)), "Monday 4 January, Al Hail North", font=B_, fill=WT + (int(255 * k),), anchor="ma")
    return im


def one(a):
    fn, dst, t = a; im = Image.open(fn).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 2)); x = np.asarray(im).astype(np.float32) / 255
    b = np.asarray(Image.fromarray((np.clip((x - .72) / .28, 0, 1) * 255).astype(np.uint8)).resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    x = 1 - (1 - x) * (1 - b * .30); l = x.mean(2, keepdims=True); x = l + (x - l) * 1.10; x = np.clip((x - .035) / .965, 0, 1); x = x * .55 + (x * x * (3 - 2 * x)) * .45; hot = np.clip((x[..., 0] - np.maximum(x[..., 1] * 1.3, x[..., 2])) * 1.9, 0, 1); x[..., 1] = np.clip(x[..., 1] * (1 + .30 * hot), 0, 1);   # orange stays orange, greys stay grey
    x *= VIG
    if t >= 9: x[:760] *= (1 - .22 * out((t - 9) / .6) * np.linspace(1, 0, 760) ** .7)[:, None, None]
    im = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    if t >= 9 or t < 2.4: im = Image.alpha_composite(im, title(t))
    y = np.asarray(im.convert("RGB")).astype(np.float32); r = np.random.default_rng(int(t * 1000)); g = np.asarray(Image.fromarray((r.normal(128, 26, (H // 2 * 1, W // 2)).clip(0, 255)).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) - 128
    Image.fromarray(np.clip(y + g[..., None] * .075, 0, 255).astype(np.uint8)).save(dst, quality=96, subsampling=0); return dst


if __name__ == "__main__":
    src, dst = sys.argv[1:3]; st = int(sys.argv[3]) if len(sys.argv) > 3 else 1; fs = sorted(glob.glob(src + "/*.png")); n = [int(os.path.basename(f)[:4]) for f in fs]
    assert n == list(range(0, 274, st)), f"missing frames: {sorted(set(range(0, 274, st)) - set(n))[:9]}"
    tmp = src.rstrip("/") + "-fin"; os.makedirs(tmp, exist_ok=True)
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, [(f, f"{tmp}/{i:04d}.jpg", k / FPS) for i, (f, k) in enumerate(zip(fs, n))], chunksize=4))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS / st), "-i", tmp + "/%04d.jpg", "-i", SP + "/film3d.wav", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", dst], check=True); print(dst, os.path.getsize(dst) // 1024, "KB")
