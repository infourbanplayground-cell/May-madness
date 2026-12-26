"""The story picture for the caller poll, posted before the 45 s film: his nine screens ask WHO IS HE? and the ninth carries the club's logo.
Space is left for Instagram's own poll sticker. It must not give the answer away. python3.13 ops/heist-caller-poll.py <work> <out dir>"""
import sys, pathlib, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, OUT = map(pathlib.Path, sys.argv[1:3]); R = pathlib.Path(__file__).resolve().parent.parent
im = cv2.imread(str(W/'k/room/0001.jpg')).astype(np.float32) / 255; h, w = im.shape[:2]; P = np.load(W/'k/screens.npy')[0]
def font(sz, wd=100, wt=900): f = ImageFont.truetype(str(W/'archivo.ttf'), sz); ax = [a['name'].decode() if isinstance(a['name'], bytes) else a['name'] for a in f.get_variation_axes()]; f.set_variation_by_axes([wd if 'idth' in a else wt for a in ax]); return f
lit = np.clip((cv2.GaussianBlur(im[..., 1], (0, 0), 1) * 255 - 34) / 22, 0, 1); rng = np.random.default_rng(4)
logo = Image.open(R/'brand/heist/heist-logo.png').convert('RGBA')
for k, c in enumerate('WHOIS*HE?'):
    q = Image.new('RGB', (800, 660), (14, 17, 30) if c == '*' else (62, 26, 10))
    if c == '*': l = logo.copy(); l.thumbnail((640, 520)); q.paste(l, ((800 - l.width) // 2, (660 - l.height) // 2), l)
    else: ImageDraw.Draw(q).text((400, 335), c, font=font(560), fill=(255, 206, 92), anchor='mm')
    a = np.asarray(q, np.float32)[..., ::-1] / 255
    if c != '*': a = a + cv2.GaussianBlur(a, (0, 0), 26) * .45; a[::6] *= .80; a[1::6] *= .88; a = a + rng.normal(0, .02, (660, 800, 1)).astype(np.float32)
    M = cv2.getPerspectiveTransform(np.float32([(8, 8), (792, 8), (792, 652), (8, 652)]), P[k].astype(np.float32)); a = cv2.warpPerspective(a, M, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, (P[k] + (P[k] - P[k].mean(0)) * .035).astype(np.int32), 1); m = (m * lit)[..., None]; im = im * (1 - m) + a * m
s = np.clip(im - .35, 0, None); im = im + cv2.GaussianBlur(s, (0, 0), 60) * .55
s = 1080 / w; im = cv2.warpAffine(im, np.float32([[s, 0, 0], [0, s, 96]]), (1080, 1920), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
y = np.arange(1920, dtype=np.float32)[:, None, None]; im = im * (1 - .72 * np.clip((y - 1270) / 160, 0, 1)) * np.clip(.25 + y / 170, 0, 1)
im = Image.fromarray((np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
d.text((540, 1668), 'REVEALED SUNDAY NIGHT', font=font(52), fill=(255, 206, 92), anchor='mm')
OUT.mkdir(parents=True, exist_ok=True); im.save(OUT/'caller-poll-story.png')
# how it looks with the sticker on, for the owner only
p = im.copy(); d = ImageDraw.Draw(p); X, Y = 200, 1262; d.rounded_rectangle((X, Y, 880, Y + 352), 36, fill='white'); d.text((540, Y + 44), 'Who is the caller?', font=font(36, 100, 700), fill=(20, 20, 20), anchor='mm')
for i, n in enumerate(sys.argv[3:7]): yy = Y + 84 + i * 64; d.rounded_rectangle((X + 24, yy, 856, yy + 54), 16, fill=(238, 238, 240)); d.text((540, yy + 27), n, font=font(28, 100, 650), fill=(30, 30, 30), anchor='mm')
p.save(OUT/'example-with-sticker.png')
