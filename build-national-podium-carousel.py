"""THE PODIUM as an Instagram carousel — six 1080x1350 slides on the app's
OXBLOOD ground (owner, 1 Dec 2026: "insta carrousel", after the podium film).

The owner's posters are 9:16 and a carousel is 4:5, so a poster is never
cropped (that would take the names off its foot and the logos off its top):
it stands WHOLE in an ivory-ruled frame on the deeper red, with the placement
and the final points under it.

  1 cover — the three together        4 3rd
  2 1st                               5 the final table, top five
  3 2nd                               6 thank you · tonight's champions · next up

Every figure is read from the live state through ops/national-standings.mjs
(the app's own engine), and the build REFUSES while a night is still to play
or if the posters' order (Hamed, Hassan, Qusai) is not the table's top three.

  ssh urbanpadel 'curl -s localhost:3011/state' > $SP/na-final.json
  node ops/national-standings.mjs $SP/na-final.json $SP/na-final-st.json
  python3.13 build-national-podium-carousel.py
  node ops/render-national-carousel.mjs
"""
import base64
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ops"))
from font_bundle import bundle  # noqa: E402

SP = "/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad"
CFG = json.load(open(os.path.join(HERE, "national-season.json"), encoding="utf-8"))
HE = json.load(open(os.path.join(HERE, "heist-season.json"), encoding="utf-8"))
P = CFG["palette"]
SD = json.load(open(os.environ.get("NA_STANDINGS") or os.path.join(SP, "na-final-st.json")))
ST = json.load(open(os.environ.get("NA_STATE") or os.path.join(SP, "na-final.json")))
ST = ST.get("state", ST)
if SD["remaining"]:
    raise SystemExit(f"nights still to play: {SD['remaining']} — the podium is not a fact yet")
TOP = SD["table"][:5]
POSTERS = [("p1-hamed.jpg", "Hamed"), ("p2-hassan.jpg", "Hassan"), ("p3-qusai.jpg", "Qusai")]
for (f, who), r in zip(POSTERS, TOP):
    if who.lower() not in r["name"].lower():
        raise SystemExit(f"poster {f} is {who} but the table has {r['name']} there")

last = ST["sessions"][-1]
PL = {p["id"]: p["name"] for p in ST["players"]}
TM = {t["id"]: t for t in last["teams"]}
fin = last["bracket"]["final"]
win = TM[fin["team1Id"] if fin["winner"] == "team1" else fin["team2Id"]]
CHAMPS = f"{PL[win['p1Id']]} & {PL[win['p2Id']]}"
SC = fin["score"]
SCORE = f"{max(SC['t1'], SC['t2'])}–{min(SC['t1'], SC['t2'])}"
D = os.path.join(HERE, "brand/national/podium")
ORD = ["1ST", "2ND", "3RD", "4TH", "5TH"]


def uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def poster_slide(n, img, kicker, place, name, pts, sub):
    return f"""<section class="slide" id="slide-{n}"><div class="trim t"></div><div class="trim b"></div>
  <div class="head"><span>{kicker}</span><span>{n}/6</span></div>
  <div class="frame"><img src="{uri(os.path.join(D, img), 'image/jpeg')}" alt=""></div>
  <div class="foot"><b class="place">{place}</b><div class="who"><span class="nm">{html.escape(name)}</span><span class="pts">{sub}</span></div></div></section>"""


def main():
    a, b, c = TOP[:3]
    lead = a["pts"] - b["pts"]
    s = []
    s.append(poster_slide(1, "podium.jpg", "56 NATIONAL SERIES · FINAL STANDINGS", "THE", "PODIUM", "", "SWIPE →"))
    s.append(poster_slide(2, POSTERS[0][0], "CHAMPION OF THE SERIES", "1ST", a["name"].upper(), a["pts"], f"{a['pts']} PTS · {lead} CLEAR"))
    s.append(poster_slide(3, POSTERS[1][0], "RUNNER-UP", "2ND", b["name"].upper(), b["pts"], f"{b['pts']} PTS"))
    s.append(poster_slide(4, POSTERS[2][0], "THIRD PLACE", "3RD", c["name"].upper(), c["pts"], f"{c['pts']} PTS"))
    rows = "".join(
        f'<div class="row{" lead" if i == 0 else ""}"><b>{ORD[i]}</b><span>{html.escape(r["name"].upper())}</span>'
        f'<em>{r["pts"]}</em><i>{"" if i == 0 else "−" + str(a["pts"] - r["pts"])}</i></div>'
        for i, r in enumerate(TOP))
    s.append(f"""<section class="slide card" id="slide-5"><div class="trim t"></div><div class="trim b"></div>
  <div class="head"><span>56 NATIONAL SERIES · VOL.9</span><span>5/6</span></div>
  <div class="big">THE FINAL<br><span class="plate">TABLE</span></div>
  <div class="table">{rows}</div>
  <div class="note">NINE NIGHTS · {SD['played']} PLAYED · SEASON POINTS</div></section>""")
    s.append(f"""<section class="slide card" id="slide-6"><div class="trim t"></div><div class="trim b"></div>
  <div class="head"><span>56 NATIONAL SERIES · VOL.9</span><span>6/6</span></div>
  <img class="mark" src="{uri(os.path.join(HERE, 'brand/national/up-logo-national.png'), 'image/png')}" alt="">
  <div class="big">THANK YOU,<br><span class="plate">MUSCAT</span></div>
  <div class="k">THE FINAL NIGHT'S CHAMPIONS</div>
  <div class="line">{html.escape(CHAMPS.upper())} · {SCORE}</div>
  <div class="next"><div class="k">NEXT UP</div><div class="line">MUSCAT HEIST · WED 2 DEC · {HE['time']}</div>
  <div class="url">{HE['host']}</div></div></section>""")

    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{bundle()}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#222;display:flex;flex-direction:column;gap:20px;padding:20px}}
.slide{{position:relative;width:1080px;height:1350px;overflow:hidden;flex:none;
  background:radial-gradient(110% 80% at 50% 35%,{P['appBg']} 0%,{P['appDeep']} 100%);color:{P['ivory']};
  display:flex;flex-direction:column;align-items:center}}
.trim{{position:absolute;left:36px;right:36px;height:40px;border-radius:20px;
  background:url({uri(os.path.join(HERE, 'brand/national/masar-band.png'), 'image/png')}) repeat-x;background-size:auto 40px}}
.trim.t{{top:16px}}.trim.b{{bottom:16px}}
.head{{margin-top:78px;width:880px;display:flex;justify-content:space-between;font:700 24px 'JetBrains Mono',monospace;letter-spacing:.22em;color:{P['rose']}}}
.frame{{margin-top:22px;height:960px;aspect-ratio:941/1672;border:6px solid {P['ivory']};border-radius:20px;overflow:hidden;
  box-shadow:0 0 0 10px {P['appDeep']},0 0 0 12px rgba(247,241,230,.35)}}
.frame img{{width:100%;height:100%;object-fit:cover;display:block}}
.who{{display:flex;flex-direction:column;gap:8px}}
.foot{{margin-top:26px;display:flex;align-items:center;gap:22px;max-width:960px}}
.d,.place,.nm,.big{{font-family:'Archivo',sans-serif;font-style:italic;font-variation-settings:'wdth' 125,'wght' 900;text-transform:uppercase;white-space:nowrap}}
.place{{font-size:72px;line-height:1;background:{P['ivory']};color:{P['appBg']};padding:6px 22px 12px;border-radius:12px}}
.nm{{font-size:52px;line-height:1.05;padding-right:.08em}}
.pts{{font:700 26px 'JetBrains Mono',monospace;color:{P['rose']};letter-spacing:.12em;white-space:nowrap}}
.card .big{{font-size:120px;line-height:.95;text-align:center;margin-top:70px;padding:0 .06em}}
.plate{{display:inline-block;background:{P['ivory']};color:{P['appBg']};padding:6px 30px 18px;border-radius:16px;margin-top:16px}}
.table{{margin-top:56px;width:880px;display:flex;flex-direction:column;gap:16px}}
.row{{display:flex;align-items:center;gap:24px;height:104px;padding:0 34px;border-radius:52px;background:rgba(26,10,12,.32);border:2px solid rgba(247,241,230,.2)}}
.row.lead{{background:{P['ivory']};color:{P['appBg']}}}
.row b{{font:italic 900 38px 'Archivo';font-variation-settings:'wdth' 125,'wght' 900;width:120px;flex:none;padding-right:.08em}}
.row span{{flex:1;font:italic 900 38px 'Archivo';font-variation-settings:'wdth' 100,'wght' 900;white-space:nowrap;overflow:hidden}}
.row em{{font:italic 900 52px 'Archivo';font-variation-settings:'wdth' 125,'wght' 900}}
.row i{{width:90px;text-align:right;font:700 26px 'JetBrains Mono',monospace;font-style:normal;color:{P['rose']}}}
.note{{margin-top:40px;font:700 22px 'JetBrains Mono',monospace;letter-spacing:.2em;color:{P['rose']}}}
.mark{{width:150px;margin-top:170px}}
.card#slide-6 .big{{margin-top:40px;font-size:118px}}
.k{{margin-top:56px;font:700 24px 'JetBrains Mono',monospace;letter-spacing:.24em;color:{P['rose']};text-align:center}}
.line{{margin-top:14px;font:italic 900 42px 'Archivo';font-variation-settings:'wdth' 110,'wght' 900;text-align:center;white-space:nowrap}}
.next{{margin-top:20px;display:flex;flex-direction:column;align-items:center}}
.url{{margin-top:12px;font:700 28px 'JetBrains Mono',monospace;color:#fff}}
</style></head><body>{''.join(s)}</body></html>"""
    out = os.path.join(SP, "national-carousel.html")
    open(out, "w", encoding="utf-8").write(page)

    cap = f"""56 NATIONAL SERIES — THE PODIUM 🇴🇲

Nine nights. One table. Here's how it finished:

🥇 {a['name']} — {a['pts']} pts
🥈 {b['name']} — {b['pts']} pts
🥉 {c['name']} — {c['pts']} pts

{lead} points between first and second after nine nights. What a season.

The final night went to {CHAMPS}, {SCORE} in the final.

Thank you to every player who signed up, every partner, every scorer and everyone who came to watch. Muscat Heist starts Wed 2 Dec — {HE['host']}

#urbanpadel #padel #oman #muscat #56nationalseries
"""
    os.makedirs(os.path.join(HERE, "brand/national/posts/carousel"), exist_ok=True)
    open(os.path.join(HERE, "brand/national/posts/carousel/CAPTION.txt"), "w").write(cap)
    print(f"-> {out}; champions of the final night {CHAMPS} {SCORE}; podium {a['name']} {a['pts']}, {b['name']} {b['pts']}, {c['name']} {c['pts']}")


main()
