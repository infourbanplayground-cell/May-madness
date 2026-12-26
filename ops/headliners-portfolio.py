"""The HEADLINERS portfolio: every night's kiosk and posts in one PDF, for the OWNER ONLY (it names the secret genres).
First shoot them: NIGHT=n SHOTS=1 ONLY=r1done SCREENS=session,nightshare and NIGHT=n SHOTS=1 WALL=1 SCREENS=kiosk,done
through ops/check-headliners-app.mjs. Then: python3.13 ops/headliners-portfolio.py <shots dir> <out dir>; node ops/render-headliners-portfolio.mjs <out dir>
The PDF is never committed or published."""
import sys, json, pathlib, base64, io
from PIL import Image
R = pathlib.Path(__file__).resolve().parent.parent; SH, OUT = map(pathlib.Path, sys.argv[1:3]); OUT.mkdir(parents=True, exist_ok=True)
S = json.loads((R/'headliners-season.json').read_text())
import datetime as dt
day = lambda d: dt.date.fromisoformat(d).strftime('%a %-d %b')
def img(p, w):
    im = Image.open(p).convert('RGB'); im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS) if im.width > w else im
    b = io.BytesIO(); im.save(b, 'JPEG', quality=84, optimize=True); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
f64 = lambda p: 'data:font/woff2;base64,'+base64.b64encode(p.read_bytes()).decode()
def font(name): return f64(next(p for p in sorted((R/'brand/headliners/fonts').glob('*.woff2')) if name.lower() in p.name.lower()))
# ground, ink, accent; what the night is made of; the object behind each post
N = {
 1: ('#14100e','#f1ebdf','#e5301f','Torn posters, black paint and a wooden stage floor.', dict(draw='Festival bill',lineup='Ripped gig posters',tables='Taped set lists',bracket='Back of a tour shirt',single='A 45 single',champions='The album',points='The chart')),
 2: ('#3c0d22','#ffeccd','#f7a823','Warm retro 80s: sunset stripes, vinyl and a dance floor.', dict(draw='Four TVs',lineup='Dance floor',tables='The jukebox',bracket='Record label, side A and B',single='Giant 45',champions='Gold record',points='Sunset stripes')),
 3: ('#17130f','#fff4e0','#f2b01e','A red boombox and its yellow twin, magazine photos, brick.', dict(draw='Shoe boxes',lineup='Brick wall',tables='Red boombox',bracket='Yellow boombox',single='Mixtape case',champions='Magazine cover',points='Gold chain')),
 4: ('#3a120c','#fbeccb','#e2a03a','Cassettes on a woven rug, the oud, walnut and old paper.', dict(draw='Brass tray',lineup='Two arches',tables='Tapes in their cases',bracket='The oud',single='Photo and cassette',champions='Window at night',points='The drum')),
 5: ('#0b1a4d','#f3f1ea','#ff5a36','White decks on cobalt blue, faders and festival wristbands.', dict(draw='Festival timetable',lineup='LED towers',tables='The DJ booth',bracket='Wristbands',single='Deck screen',champions='Main stage',points='Levels')),
 6: ('#07241c','#f7ecd2','#f3b23c','An emerald theatre sign, a piano and a small club at night.', dict(draw='Club tables',lineup='Open programme',tables='Theatre sign',bracket='Piano keys',single='Ticket',champions='Poster case',points='Chalkboard')),
 10: ('#23103c','#fbeed2','#e6b34a','The last night: purple velvet, gold and an opera house.', dict(draw='Seating plan',lineup='Two spotlights',tables='Sheet music',bracket='Opera boxes',single='Sealed invitation',champions='Oil painting',points='Honours board')),
}
IDEA = {
 7: ('#0f6f73','#ffffff','#ff8fc7','Bright and playful: bubblegum pink and turquoise.', ['Photo booth strips for the line-ups','A sticker sheet for the tables','A claw machine for the knockout','A magazine poster for the champions']),
 8: ('#20391f','#fdeecb','#f0a92c','Green, mustard and big rounded letters.', ['A painted tour van for the line-ups','Amplifiers for the tables','A bass guitar neck for the knockout','A roller rink sign for the champions']),
 9: ('#0a0d14','#f4f8ff','#9fd0ff','Black sky, white floodlights, a full house.', ['The tunnel for the line-ups','A giant scoreboard for the tables','Seat blocks for the knockout','Fireworks over the pitch for the champions']),
}
LAB = dict(draw='The draw',lineup='Line-up',tables='Group tables',bracket='Knockout',single='Every pair: the single',champions='Champions: the album',points='Points of the night')
G = {g['night']: g for g in S['genres']}; dbl = set(S['doubleNights'])
head = lambda n, sub: f'<header><b>Night {n}</b><span>{day(G[n]["date"])}{" · Double points" if G[n]["date"] in dbl else ""}</span><i>{sub}</i></header>'
pages = []
def tile(n):
    if n in N: src = img(SH/f'shots-n{n}/w-kiosk.png', 380)
    else: src = img(R/f'brand/themes-vol11/headliners/covers/c{n}.jpg', 380)
    return f'<div class="t{"" if n in N else " idea"}"><div class="p" style="background-image:url({src})"></div><b>{n}. {G[n]["genre"]}</b><span>{day(G[n]["date"])}{"" if n in N else ", idea only"}</span></div>'
logo = next((R/'brand/headliners').glob('*logo*.png'), None)
pages.append(f'''<section class="cover" style="--g:#12100f;--i:#f4eee2;--a:#ff4a14"><h1>Headliners</h1><p>Ten nights, ten different looks. Mon 4 Jan to Wed 3 Feb, Al Hail North.</p><div class="ten">{"".join(tile(n) for n in range(1,11))}</div>
<p class="ex">Names and scores come from a Heist night, as an example.</p>
<footer>Private: this names every secret genre. Please don't share it with players.</footer></section>''')
for n in range(1, 11):
    g = G[n]
    if n in N:
        bg, ink, ac, line, ob = N[n]; st = f'--g:{bg};--i:{ink};--a:{ac}'; P = lambda k, w=640: img(SH/f'shots-n{n}/post-{k}.png', w)
        ar = ' dir="rtl" class="ar"' if any('\u0600' <= c <= '\u06ff' for c in g['album']) else ''
        pages.append(f'''<section style="{st}">{head(n,'The night')}<div class="hero"><figure><img src="{img(SH/f'shots-n{n}/w-kiosk.png',1000)}"><figcaption><b>The kiosk</b> during play</figcaption></figure>
<div class="side"><h2>{g['genre']}</h2><p>{line}</p><p class="al">Album: <span{ar}>{g['album']}</span></p><figure><img src="{P('champions',760)}"><figcaption><b>{LAB['champions']}</b> {ob['champions']}</figcaption></figure></div></div></section>''')
        pages.append(f'''<section style="{st}">{head(n,'The posts')}<div class="six">{"".join(f'<figure><img src="{P(k)}"><figcaption><b>{LAB[k]}</b> {ob[k]}</figcaption></figure>' for k in ('draw','lineup','tables','bracket','single','points'))}</div></section>''')
    else:
        bg, ink, ac, line, ob = IDEA[n]
        pages.append(f'''<section style="--g:{bg};--i:{ink};--a:{ac}">{head(n,'Idea, not built yet')}<div class="concept"><h2>{g['genre']}</h2><p>{line}</p><p class="al">Album: <span>{g['album']}</span></p><div class="row"><figure><img src="{img(R/f'brand/themes-vol11/headliners/covers/c{n}.jpg',900)}"><figcaption>First cover sketch. The final will be photographed objects like the other nights.</figcaption></figure><div><h3>What I would build</h3><ul>{"".join(f'<li>{x}</li>' for x in ob)}</ul></div></div></div></section>''')
css = '''@font-face{font-family:An;src:url(%s)}@font-face{font-family:Fg;src:url(%s);font-weight:400 700}
@page{size:1080px 1350px;margin:0}*{box-sizing:border-box;margin:0}body{font:26px/1.35 Fg,sans-serif}section{width:1080px;height:1350px;background:var(--g);color:var(--i);padding:48px 52px;break-after:page;position:relative;overflow:hidden;-webkit-print-color-adjust:exact}
header{display:flex;gap:18px;align-items:baseline;height:56px;font-size:27px}header b{color:var(--a);font-weight:700}header i{font-style:normal;margin-left:auto;opacity:.85}
h1,h2{font-family:An;font-weight:400;line-height:1.05}h1{font-size:150px;color:var(--a)}h2{font-size:84px;margin-bottom:10px}
figure img{display:block;width:100%%;border-radius:10px}figcaption{font-size:22px;margin-top:9px;line-height:1.25}figcaption b{display:block;font-weight:700;color:var(--a)}
.hero{display:grid;grid-template-columns:560px 1fr;gap:34px;margin-top:40px}.side p{font-size:27px;margin-bottom:12px}.al{color:var(--a)}.ar{font-size:32px}.side figure{margin-top:22px}
.six{display:grid;grid-template-columns:repeat(3,1fr);gap:18px 22px;margin-top:12px}.six figure img{height:510px;width:auto}
.cover p{font-size:30px;margin:12px 0 30px}.ten{display:grid;grid-template-columns:repeat(5,1fr);gap:26px 16px}.t .p{height:352px;background-size:cover;background-position:center top;border-radius:8px;margin-bottom:9px}.t b{display:block;font-size:25px;line-height:1.2}.t span{font-size:20px;opacity:.85}.cover .ex{position:absolute;left:52px;bottom:84px;margin:0;font-size:23px}.cover footer{position:absolute;left:52px;bottom:46px;font-size:23px;color:var(--a)}
.concept{margin-top:40px}.concept h2{font-size:150px}.concept>p{font-size:34px;margin-bottom:12px}.row{margin-top:26px;display:grid;grid-template-columns:560px 1fr;gap:40px}h3{font-size:32px;color:var(--a);margin-bottom:16px}ul{padding-left:26px}li{font-size:30px;margin-bottom:18px;line-height:1.3}''' % (font('anton'), font('familjen'))
(OUT/'portfolio.html').write_text(f'<!doctype html><meta charset="utf-8"><title>Headliners portfolio</title><style>{css}</style>'+''.join(pages)); print(len(pages), 'pages')
