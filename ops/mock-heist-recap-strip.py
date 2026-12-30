#!/usr/bin/env python3
"""The recap carousel as ONE long picture: the vault room runs behind every slide, cards and medals cross the slide edges. python3 ops/mock-heist-recap-strip.py <scratch> <out.jpg>  (a still mock-up; numbers of the last night are placeholders)"""
import sys, os, math, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; SC, OUT = sys.argv[1:3]; W, H, N = 1080, 1350, 9; F = lambda f, z: ImageFont.truetype(f"{SC}/g8/{f}.ttf", z); G = (255, 204, 98); C = (250, 242, 228)
r = Image.open(R + "brand/heist/nights/ep09/vault-part-2/art/07-empty-corner.jpg").convert("RGB"); r = r.crop((0, 470, 1152, 2048)).resize((1080, int(1578 * 1080 / 1152))); r = r.crop((0, r.height - H, 1080, r.height)); bg = Image.new("RGBA", (W * N, H))
for i in range(N): bg.paste(r if i % 2 == 0 else r.transpose(0), (i * W, 0))
bg = Image.eval(bg.convert("RGB"), lambda v: int(v * .82)).convert("RGBA")
def shadow(im, x, y): 
    a = im.split()[3]; s = Image.new("RGBA", (im.width + 160, im.height + 160)); s.paste((0, 0, 0, 215), (80, 95), a); bg.alpha_composite(s.filter(ImageFilter.GaussianBlur(28)), (max(0, x - 80), max(0, y - 80))) if y >= 80 or 1 else 0
def card(pic, w, top, name, sub, x, y, ang=0, crop=.5):
    h = int(w * 1.42); c = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(c); R_ = int(w * .055); b = max(5, w // 60); gy = np.linspace(0, 1, h)[:, None]; gx = np.linspace(0, 1, w)[None]; s = .5 + .5 * np.sin((gx + gy) * 7.5); gold = np.dstack([170 + 85 * s, 118 + 92 * s, 40 + 80 * s]).astype(np.uint8); m = Image.new("L", (w, h)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), R_, fill=255); c.paste(Image.fromarray(gold), (0, 0), m)
    p = Image.open(pic).convert("RGB"); iw, ih = w - 2 * b, h - 2 * b; k = max(iw / p.width, ih / p.height); p = p.resize((int(p.width * k) + 1, int(p.height * k) + 1), Image.LANCZOS); ox = int((p.width - iw) * crop); p = p.crop((ox, 0, ox + iw, ih)); fade = np.asarray(p, float) * (1 - .93 * np.clip((np.linspace(0, 1, ih) - .60) / .24, 0, 1))[:, None, None]; m = Image.new("L", (iw, ih)); ImageDraw.Draw(m).rounded_rectangle((0, 0, iw - 1, ih - 1), R_ - b, fill=255); c.paste(Image.fromarray(fade.astype(np.uint8)), (b, b), m); d = ImageDraw.Draw(c)
    z = int(w * .062); d.rounded_rectangle((w * .06, w * .06, w * .06 + F("w", z).getlength(top) + z * 1.1, w * .06 + z * 1.75), z // 2, fill=(12, 9, 16, 225), outline=G, width=2); d.text((w * .06 + z * .55, w * .06 + z * .30), top, font=F("w", z), fill=G); z = int(w * .15)
    while F("c", z).getlength(name) > w * .88: z -= 1
    d.text((w / 2, h * .855), name, font=F("c", z), fill=C, anchor="mm"); d.text((w / 2, h * .935), sub, font=F("c", int(w * .078)), fill=G, anchor="mm"); c = c.rotate(ang, Image.BICUBIC, expand=True); X, Y = int(x - c.width / 2), int(y - c.height / 2); shadow(c, X, Y); bg.alpha_composite(c, (max(0, X), max(0, Y)))
def medal(x, k=1.0, y=0, f=None):
    m = Image.open(f or f"{SC}/md/f/0109.png").convert("RGBA"); m = m.resize((int(m.width * k), int(m.height * k)), Image.LANCZOS); X = int(x - m.width / 2); shadow(m, X, y); bg.alpha_composite(m, (X, y))
def t(s, i, y, z, col=C, x=540, a="mm"): d = ImageDraw.Draw(bg); d.text((i * W + x + 4, y + 6), s, font=F("c", z), fill=(0, 0, 0, 200), anchor=a); d.text((i * W + x, y), s, font=F("c", z), fill=col, anchor=a)
P = lambda n: f"{SC}/rc/{n}.jpg"
t("THE", 0, 250, 190, x=70, a="lm"); t("SEASON", 0, 430, 230, x=70, a="lm"); t("9 NIGHTS. 98 PLAYERS.", 0, 590, 78, G, 70, "lm"); t("1 CHAMPION.", 0, 675, 78, G, 70, "lm")
for k, (a, x, y) in enumerate(((14, 250, 1090), (4, 420, 1060), (-7, 600, 1050))): card(P(("n3", "n7", "n2")[k]), 360, f"NIGHT {(3, 7, 2)[k]}", "", "", x, y, a)
card(P("n1"), 620, "NIGHT 1", "HASSAN & AAMIR", "THEY WON IT TOGETHER", W * 1.5 + 30, 700, -2); medal(W, .62)
for k in (2, 3, 4): medal(W * k, .50)
for n, x, y, a, nm in ((2, .215, 420, 2, "OMER & QUSAI"), (3, .50, 960, -2, "MAHDI & HUSAM"), (4, .785, 420, -2, "HASSAN & MOHAMMED"), (5, 1.215, 960, 2, "ALMUNTASER & SAID"), (6, 1.50, 420, -2, "KHALIL & MAHDI"), (7, 1.785, 960, 2, "HASSAN & AHMED")): card(P(f"n{n}"), 400, f"NIGHT {n}", nm, "", int(W * (2 + x)), y, a)
card(P("n8"), 480, "NIGHT 8", "AAMIR & NABEEL", "AAMIR GOES AHEAD", int(W * 4.26), 520, 2); card(P("n9"), 480, "NIGHT 9", "THE FINAL", "TONIGHT'S WINNERS", int(W * 4.74), 840, -2)
t("THE LEAD CHANGED", 5, 170, 120); t("HANDS 4 TIMES", 5, 300, 130, G); d = ImageDraw.Draw(bg); g = [0, 4, -4, -11, -5, 2, -18, 2, 8]; q = [(5 * W + 110 + i * 107, 760 - v * 14) for i, v in enumerate(g)]; d.line((5 * W + 70, 760, 6 * W - 70, 760), fill=(150, 150, 165), width=3)
for a, b, u, v in zip(q, q[1:], g, g[1:]): d.line((*a, *b), fill=G if u + v > 0 else (255, 72, 136), width=11)
for (x, y), v in zip(q, g): d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=G if v >= 0 else (255, 72, 136))
t("AAMIR IN FRONT", 5, 520, 52, G); t("HASSAN IN FRONT", 5, 1100, 52, (255, 72, 136))
card(P("t3q"), 640, "3RD", "THIRD PLACE", "AFTER THE FINAL", int(W * 6.5), 690, 3); medal(W * 6.5 + 330, .80, 0, f"{SC}/rc/m-b.png"); card(P("l4"), 660, "2ND", "HASSAN SALHI", "223 POINTS", int(W * 7.5) + 20, 700, -2, .4); medal(W * 7.5 + 350, .80, 0, f"{SC}/rc/m-s.png"); card(P("aamirv"), 720, "CHAMPION", "AAMIR AL SAADI", "231 POINTS", int(W * 8.5), 760, 0); medal(W * 8.5 + 330, .80)
bg = bg.convert("RGB"); d = ImageDraw.Draw(bg); bg.save(OUT.replace(".jpg", "-full.jpg"), quality=90); s = bg.resize((W * N // 3, H // 3), Image.LANCZOS); o = Image.new("RGB", (W * 5 // 3 + 80, 2 * H // 3 + 60), (238, 238, 240))
for i in range(N): o.paste(s.crop((i * 360, 0, i * 360 + 360, 450)), (20 + (i % 5) * 364, 20 + (i // 5) * 470))
o.save(OUT, quality=92)
