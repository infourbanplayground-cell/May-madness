# -*- coding: utf-8 -*-
"""56 National Series (Vol.9) placement certificates, 1st through 5th — the BLANK set.

A4 landscape, print-ready: a 300 DPI PNG and a PDF page at exactly 297 x 210mm.
The volume's own language, not a recolour of Blackout's or the Heist's sheet:

  - THE ARCH. The content sits in an ivory Omani door — the handoff's hero
    shape, inverted the way the app's hero is (ink type on ivory) — with the
    double-line ring the handoff uses instead of a shadow. The red ground
    carries the khanjar tile, and the owner's masar weave runs inset and
    pilled across the head and the foot, as it does on every card.
  - THE LANDMARK MEDALLION straddles the apex: the FINALE's landmark (night 9
    cycles to Al Alam Palace, the same mapping the app uses), because the
    final night is where the placements are decided.
  - THE "56" is live type, white with an ink keyline and a hard green offset —
    the volume's mark as the lockup sets it — so it prints sharp at any size.
  - BILINGUAL: the series, the kicker and the placement are set in Noto Kufi
    opposite the English. The face is SUBSETTED; every Arabic word here lives
    in national-season.json's `arabic` block, and this build refuses to set a
    character the cut cannot draw (the same guard the app build carries).
  - GREEN IS THE WINNER'S EDGE AND NOTHING ELSE: only the champion's sheet
    carries the green label and the green keyline inside the arch. Placement
    is carried by the numeral and the label, never by fading.
  - NO SOFT GLOWS: hard edges only (Chromium tiles blurred shadows in print).

WHAT IS CHECKED IN IS THE BLANK SET: a ruled name line on the ivory (pen reads
on ivory, which is why the name sits inside the arch), no figures, nothing
claimed. The top five is not a fact until the final on Mon 30 Nov is played.

  python3 build-national-certificates.py
  node render-national-certificates.mjs && python3.13 pack-national-certificate-pdfs.py
"""
import base64, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle as font_bundle          # noqa: E402

BRAND = os.path.join(HERE, "brand", "national")
OUT = os.path.join(HERE, "brand", "certificates-national")
S = json.load(open(os.path.join(HERE, "national-season.json")))
P = S["palette"]
RED, DEEP, IVORY, INK, ROSE, GREEN, MUTED = (P["bg"], P["deep"], P["ivory"], P["ink"],
                                             P["rose"], P["green"], P["muted"])
AR = S["arabic"]

PLACES = {
    1: dict(ord_="1ST", word="first",  label="SEASON CHAMPION"),
    2: dict(ord_="2ND", word="second", label="RUNNER-UP"),
    3: dict(ord_="3RD", word="third",  label="THIRD PLACE"),
    4: dict(ord_="4TH", word="fourth", label="TOP FIVE"),
    5: dict(ord_="5TH", word="fifth",  label="TOP FIVE"),
}


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


def kufi_guard(strings):
    """Refuse to set Arabic the subsetted Kufi cannot draw (it would fall back silently)."""
    cov = set(open(os.path.join(HERE, "brand", "fonts", "kufi-coverage.txt"), encoding="utf-8").read())
    miss = sorted({c for s in strings for c in s if "؀" <= c <= "ۿ" and c not in cov})
    if miss:
        raise SystemExit(f"Kufi subset cannot draw {' '.join(miss)} — add the word to "
                         "national-season.json's arabic block and run ops/vendor-fonts.py")


def finale_landmark():
    i = len(S["nights"]) - 1
    return S["landmarks"][i % len(S["landmarks"])]


def build_html(place):
    p = PLACES[place]
    champ = place == 1
    last = datetime.date.fromisoformat(S["finalsDate"])
    date_str = f"{last.day} {last.strftime('%B %Y')}"
    lm = finale_landmark()
    sil = b64(os.path.join(BRAND, "silhouettes", lm["asset"] + "-white.png"))
    tile = b64(os.path.join(BRAND, "handoff", "assets", "khanjar-tile-red.png"))
    band = b64(os.path.join(BRAND, "masar-band.png"))
    mark = b64(os.path.join(BRAND, "up-logo-national.png"))
    prize = S["seasonPrizes"][place - 1] if place <= len(S["seasonPrizes"]) else None
    ar_place = AR["places"][place - 1]
    kufi_guard([AR["certificate"], ar_place, S["nameAr"], lm["nameAr"]])
    accent = GREEN if champ else RED
    label_bg, label_fg = (GREEN, "#FFFFFF") if champ else (INK, IVORY)
    tag1, tag2 = [x.strip() + "." for x in S["tagline"].split(".") if x.strip()]
    side_right = (f"""<div class="mono k">Season prize</div><div class="disp prize">{prize}<span>OMR</span></div>"""
                  if prize else
                  f"""<div class="mono k">Season</div><div class="disp prize">{S['sessions']}<span>nights</span></div>""")
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{font_bundle()}
@page {{ size: A4 landscape; margin: 0; }}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:297mm;height:210mm;overflow:hidden}}
body{{background:{RED};color:{IVORY};font-family:'Archivo',sans-serif;position:relative;
  -webkit-print-color-adjust:exact;print-color-adjust:exact}}
.tile{{position:absolute;inset:0;background:url(data:image/png;base64,{tile}) 0 0/34mm 34mm repeat;opacity:.16}}
.vig{{position:absolute;inset:0;background:radial-gradient(70% 80% at 50% 45%,rgba(184,20,31,0) 55%,rgba(110,10,18,.45))}}
/* the owner's masar weave: inset and pilled, keeping its 100:56 repeat */
.band{{position:absolute;left:12mm;right:12mm;height:5mm;border-radius:99mm;overflow:hidden;
  background:url(data:image/png;base64,{band}) 0 0/8.93mm 5mm repeat-x}}
.band.t{{top:7mm}} .band.b{{bottom:7mm}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:700;text-transform:uppercase}}
.disp{{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;
  font-stretch:125%;font-weight:900}}
.ar{{font-family:'Noto Kufi Arabic',sans-serif;font-weight:700;direction:rtl}}

/* THE ARCH — an Omani door, ivory, with the handoff's double-line ring */
.arch{{position:absolute;left:72.5mm;width:152mm;top:25mm;height:166mm;background:{IVORY};color:{INK};
  border-radius:76mm 76mm 3mm 3mm;box-shadow:0 0 0 1.5mm {RED},0 0 0 2.2mm {IVORY}}}
.arch::before{{content:"";position:absolute;inset:3.4mm;border-radius:72.6mm 72.6mm 1.6mm 1.6mm;
  border:.5pt solid {accent};opacity:{.9 if champ else .55}}}
.medal{{position:absolute;left:50%;top:0;width:24mm;height:24mm;margin:-12mm 0 0 -12mm;border-radius:50%;
  background:{DEEP} url(data:image/png;base64,{sil}) center/86% no-repeat;
  box-shadow:0 0 0 .9mm {IVORY},0 0 0 1.6mm {GREEN}}}
.in{{position:absolute;left:0;right:0;top:21mm;bottom:0;display:flex;flex-direction:column;align-items:center;text-align:center}}
.kick-ar{{font-size:10pt;color:{RED};line-height:1.5}}
.kick{{font-size:6.6pt;letter-spacing:.36em;color:{MUTED};margin-top:.6mm;padding-left:.36em}}
.place{{font-size:42pt;line-height:1.08;color:{RED};margin-top:3.4mm;white-space:nowrap;padding:0 .08em}}
.place-ar{{font-size:13pt;color:{RED};line-height:1.6;margin-top:1.4mm}}
.label{{display:inline-block;margin-top:2.6mm;padding:1.8mm 6.5mm;border-radius:99mm;background:{label_bg};color:{label_fg};
  font-size:9pt;letter-spacing:.26em;padding-right:calc(6.5mm - .26em)}}
.awarded{{font-size:9pt;color:{MUTED};margin-top:9mm;font-style:italic}}
.line{{width:112mm;height:0;border-bottom:.8pt solid {INK};margin-top:17mm}}
.hint{{font-size:5.8pt;letter-spacing:.32em;color:{MUTED};margin-top:1.8mm}}
.body{{font-size:9pt;line-height:1.65;color:{INK};margin-top:8mm;max-width:118mm}}
.body b{{font-weight:800}}
.sign{{position:absolute;left:17mm;right:17mm;bottom:17mm;display:flex;justify-content:space-between;align-items:flex-end}}
.sign > div{{width:46mm;text-align:center}}
.sign .srule{{border-bottom:.6pt solid {INK};height:9mm}}
.sign .mono{{font-size:5.4pt;letter-spacing:.26em;color:{MUTED};margin-top:1.6mm}}
.sign .date{{font-size:7.4pt;letter-spacing:.14em;color:{INK};height:9mm;display:flex;align-items:flex-end;justify-content:center;
  border-bottom:.6pt solid {INK};padding-bottom:1mm}}
.trim{{position:absolute;left:30mm;right:30mm;bottom:7mm;height:3.2mm;border-radius:99mm;
  background:url(data:image/png;base64,{band}) 0 0/5.71mm 3.2mm repeat-x}}

/* the two wings on the red */
.wing{{position:absolute;top:36mm;bottom:36mm;width:52mm;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.wing.l{{left:13mm}} .wing.r{{right:13mm}}
.mark{{height:21mm;width:auto}}
.n56{{font-size:58pt;line-height:1;color:#fff;margin-top:5mm;-webkit-text-stroke:.9pt {INK};
  text-shadow:.9mm .9mm 0 {INK},1.5mm 1.5mm 0 {GREEN};padding-right:1.5mm}}
.nat{{font-size:15pt;line-height:1.08;color:{IVORY};margin-top:3.4mm}}
.vol{{font-size:5.8pt;letter-spacing:.28em;color:{ROSE};margin-top:3.2mm;line-height:1.7}}
.ser-ar{{font-size:15pt;color:{IVORY};line-height:1.5}}
.tag{{font-size:10.5pt;line-height:1.25;color:{IVORY};margin-top:2.4mm}}
.tag em{{color:{ROSE}}}
.rule{{width:20mm;height:.6pt;background:{ROSE};opacity:.7;margin:5mm 0}}
.k{{font-size:5.8pt;letter-spacing:.3em;color:{ROSE}}}
.prize{{font-size:30pt;line-height:1.1;color:#fff;margin-top:1mm}}
.prize span{{font-size:10pt;margin-left:1.6mm;color:{IVORY}}}
.lm{{font-size:7pt;letter-spacing:.14em;color:{IVORY};margin-top:1.4mm;line-height:1.5}}
.lm-ar{{font-size:9pt;color:{ROSE};line-height:1.5}}
</style></head><body class="blank">
<div class="tile"></div><div class="vig"></div>
<div class="band t"></div><div class="band b"></div>

<div class="wing l">
  <img class="mark" src="data:image/png;base64,{mark}" alt="Urban Playground">
  <div class="disp n56">56</div>
  <div class="disp nat">NATIONAL<br>SERIES</div>
  <div class="mono vol">Urban Social Series<br>{S['volume']} · {S['monthUpper']} {last.year}</div>
</div>

<div class="arch">
  <div class="medal" title="{lm['nameEn']}"></div>
  <div class="in">
    <div class="ar kick-ar">{AR['certificate']}</div>
    <div class="mono kick">Certificate of achievement</div>
    <div class="disp place">{p['ord_']} PLACE</div>
    <div class="ar place-ar">{ar_place}</div>
    <div><span class="disp label">{p['label']}</span></div>
    <div class="awarded">This certificate is proudly awarded to</div>
    <div class="line"></div>
    <div class="mono hint">Name</div>
    <div class="body">for finishing <b>{p['word']}</b> in the <b>{S['nameTitle']}</b> — {S['sessions']} nights of group play
      and knockouts at Urban Playground, Muscat, through {S['month']} {last.year}.</div>
  </div>
  <div class="sign">
    <div><div class="srule"></div><div class="mono">Tournament director</div></div>
    <div><div class="date mono">{date_str}</div><div class="mono">Awarded</div></div>
  </div>
  <div class="trim"></div>
</div>

<div class="wing r">
  <div class="ar ser-ar">{S['nameAr']}</div>
  <div class="disp tag">{tag1}<br><em>{tag2}</em></div>
  <div class="rule"></div>
  {side_right}
  <div class="rule"></div>
  <div class="mono k">The final · night {S['sessions']}</div>
  <div class="mono lm">{lm['nameEn']}</div>
  <div class="ar lm-ar">{lm['nameAr']}</div>
</div>
</body></html>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    assert S["finalsDate"] == S["nights"][-1], "finalsDate is not the last night"
    assert len(AR["places"]) >= len(PLACES), "national-season.json arabic.places is short"
    for place in PLACES:
        h = os.path.join(OUT, f"na-certificate-{place}.html")
        html = build_html(place)
        open(h, "w").write(html)
        print(f"built {os.path.basename(h)}  ({len(html)/1024:.0f}KB)  blank name line")
    print("\nnow render:  node render-national-certificates.mjs")


if __name__ == "__main__":
    main()
