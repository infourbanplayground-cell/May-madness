# -*- coding: utf-8 -*-
"""FORTS, the strategy layer (owner, 22 Dec 2026: "mock up the target vote, fort powers and secret bet").
Same map, houses and faces as ops/mock-forts.py; who holds what is read off that map. Votes and results are ILLUSTRATIVE.
  python3.13 ops/mock-forts-play.py && FACE=Rakkas OUT=brand/themes-vol11/forts IDS=ft-vote,ft-powers,ft-bet,ft-reveal \\
  node ops/render-mock-showdown.mjs"""
import importlib.util, os
s = importlib.util.spec_from_file_location("F", os.path.join(os.path.dirname(os.path.abspath(__file__)), "mock-forts.py")); F = importlib.util.module_from_spec(s); s.loader.exec_module(F)
H, OWN, head, short, crest = F.HOUSES, F.OWN, F.head, F.short, F.crest
ME = "NIZWA"; C, DK, LT = H[ME][:3]
POWER = {"Izki": "shield", "Sinaw": "raid", "Sur": "dhow", "Khasab": "lookout"}
assert OWN["Izki"] == OWN["Sinaw"] == ME and OWN["Sur"] == OWN["Samail"] == "NAKHAL" and "Khasab" not in OWN and "Ghaba" not in OWN
near = lambda t: any(F.CELLS[t].intersection(F.LAND).distance(F.CELLS[m].intersection(F.LAND)) < 1 for m in OWN if OWN[m] == ME)
assert all(near(t) for t in ("Sur", "Samail", "Ghaba"))
CREAM, NIGHT, GOLD = "#FFF4DC", "#0B1719", "#FFC765"


def art(k, a, b, d):
    """One flat picture per power, 300x230: a light, b mid, d dark."""
    if k == "shield": return f'<path d="M150 18 L246 48 V118 Q246 186 150 222 Q54 186 54 118 V48Z" fill="{a}"/><path d="M150 18 L246 48 V118 Q246 186 150 222Z" fill="{b}"/><g transform="translate(76 44) scale(1.62)">{F.glyph(ME).replace(CREAM, d)}</g><path d="M150 18 L246 48 V118 Q246 186 150 222 Q54 186 54 118 V48Z" fill="none" stroke="{d}" stroke-width="7"/>'
    if k == "dhow": return f'<path d="M128 40 L122 170" stroke="{d}" stroke-width="9"/><path d="M36 148 Q120 60 232 4 Q258 92 226 152 Q130 128 36 148Z" fill="{a}"/><path d="M232 4 Q258 92 226 152 Q186 142 150 140 Q206 82 232 4Z" fill="{b}"/><path d="M22 166 H284 Q262 208 214 214 H92 Q44 208 22 166Z" fill="{d}"/><path d="M22 166 H284 L278 180 H29Z" fill="{b}"/><path d="M0 222 q19 -13 38 0 t38 0 t38 0 t38 0 t38 0 t38 0 t38 0 t38 0" fill="none" stroke="{a}" stroke-width="6"/>'
    if k == "raid": return "".join(f'<g transform="translate({x} {y}) scale({q})"><path d="M0 -6 V190" stroke="{d}" stroke-width="10"/><path d="M4 0 H112 L88 34 L112 68 H4Z" fill="{f}"/></g>' for x, y, q, f in ((52, 34, .95, b), (150, 16, 1.06, a))) + f'<path d="M14 224 Q80 178 150 196 T290 224Z" fill="{d}"/>'
    return f'<path d="M150 74 L300 12 V128Z" fill="{a}" opacity=".55"/><path d="M150 74 L0 22 V118Z" fill="{a}" opacity=".32"/>' + F.cren(112, 102, 76, 4, 13, a) + f'<path d="M112 100 h76 l10 126 h-96z" fill="{a}"/><path d="M158 100 h30 l10 126 h-32z" fill="{b}"/><circle cx="150" cy="74" r="17" fill="{GOLD}"/><path d="M142 226 v-34 a10 10 0 0 1 20 0 v34z" fill="{d}"/>'


def land(t, col, w, h, st=""):
    g = F.CELLS[t].intersection(F.LAND); x0, y0, x1, y1 = g.bounds; k = min(w / (x1 - x0), h / (y1 - y0))
    return f'<svg style="display:block;overflow:visible;{st}" viewBox="{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}" width="{w}" height="{h}"><path d="{F.path(g)}" transform="translate(0 {9 / k:.2f})" fill="#04090A"/><path d="{F.path(g)}" fill="{col}" stroke="{CREAM}" stroke-width="{4 / k:.2f}" stroke-linejoin="round"/></svg>'


def vote():
    opts = [("Sur", H["NAKHAL"][0], "Nakhal hold it", "Comes with the dhow", ["Hassan Salhi", "Majdi", "Zak"]), ("Samail", H["NAKHAL"][0], "Nakhal hold it", "No power, right beside their home fort", ["Anas"]), ("Ghaba", "#6E7C78", "Nobody holds it", "No power, but nobody can guard it", ["Said Habsi"])]; out = ""
    for i, (t, col, who, why, vs) in enumerate(opts):
        on = i == 0; fs = "".join(f'<span style="margin-left:{0 if j == 0 else -14}px;display:inline-flex">{head(n, 74)}</span>' for j, n in enumerate(vs))
        out += (f'<div style="position:relative;height:252px;margin-top:18px;background:{"#1D3A3C" if on else "#13272A"};{f"box-shadow:inset 0 0 0 6px {GOLD}" if on else ""}">'
                f'<div class="a" style="left:34px;top:38px;width:190px;height:176px;display:flex;align-items:center;justify-content:center">{land(t, col, 186, 160)}</div>'
                f'<div class="a" style="left:264px;top:28px"><div class="K" style="font-size:78px">{t}</div><div style="font-size:33px;margin-top:8px;color:{LT if False else GOLD if who[0] != "N" or who == "Nobody holds it" else H["NAKHAL"][2]}">{who}</div><div style="font-size:33px;margin-top:4px" class="mut">{why}</div></div>'
                f'<div class="a row" style="left:264px;bottom:-999px"></div><div class="a" style="right:32px;top:26px;text-align:right"><div class="K" style="font-size:88px;color:{GOLD if on else CREAM}">{len(vs)}</div></div><div class="a row" style="right:32px;bottom:26px">{fs}</div></div>')
    return f"""<div class="board" id="ft-vote">
  <div class="a" style="left:0;right:0;top:0;height:560px;overflow:hidden;background:linear-gradient(200deg,{C},{DK} 70%,{NIGHT})"><div class="a" style="right:40px;top:-150px">{F.war_map("v", 700, [("Sur", -24, 44, "end"), ("Samail", -20, -14, "end"), ("Ghaba", 20, 10, "start")], ["Sur", "Samail", "Ghaba"], crests=False)}</div><div class="a" style="inset:0;background:linear-gradient(90deg,{DK} 6%,transparent 62%),linear-gradient(transparent 66%,{NIGHT})"></div></div>
  <div class="a" style="left:50px;top:64px">{crest(ME, 104)}</div>
  <div class="a" style="left:50px;top:226px;z-index:3"><div class="K" style="font-size:150px;text-shadow:0 8px 0 {DK}">Who do<br>we hit?</div></div>
  <div class="a" style="left:50px;right:50px;top:556px;z-index:3"><div class="row" style="justify-content:space-between;font-size:38px"><span>One vote each. You picked <b class="gd">Sur</b>.</span><span class="gd">Closes 5 PM</span></div>{out}</div>
  <div class="a" style="left:0;right:0;bottom:0;height:424px;background:#0F2023;border-top:6px solid #7A5A2A;padding:36px 50px"><div class="K" style="font-size:62px">Now guard one of ours</div>
   <div style="font-size:35px;line-height:1.3;margin-top:14px" class="mut">They are voting too. Guess where they will come. Guarded land only falls to the night's best house.</div>
   <div class="row" style="gap:16px;margin-top:28px">{"".join(f'<div style="flex:1;text-align:center;padding:24px 0;font-size:39px;font-weight:700;background:{GOLD if k else "#1D3A3C"};color:{NIGHT if k else CREAM}">{t}</div>' for t, k in (("Ibra", 1), ("Izki", 0), ("Al Kamil", 0)))}</div></div>
  <div class="tag">Mockup, votes invented</div></div>"""


def powers():
    cards = [("Izki", "The shield", "One of your forts cannot be taken tonight.", ME, "Ready to play"), ("Sinaw", "The raid", "Come second and still take two pieces of land.", ME, "Played on night 5"), ("Sur", "The dhow", "Attack anywhere on the coast, not only next door.", "NAKHAL", "Take Sur to get it"), ("Khasab", "The lookout", "See one house's vote before it closes.", None, "Nobody holds it yet")]; out = ""
    for i, (t, n, d, o, st) in enumerate(cards):
        c, dk, lt = H[o][:3] if o else ("#5E6E6B", "#1B2B2D", "#B9C6BE"); used = st.startswith("Played"); live = i == 0
        out += (f'<div style="position:relative;width:480px;height:640px;background:{dk};overflow:hidden;{f"box-shadow:0 0 0 7px {GOLD}" if live else f"box-shadow:0 0 0 4px {c}"}"><div class="a" style="left:0;right:0;top:0;height:316px;background:{c}">{"<div class=torch style=left:-20px;top:-60px;width:520px;height:460px></div>" if live else ""}<svg class="a" style="left:75px;top:50px" width="330" height="253" viewBox="0 0 300 230">{art(POWER[t], CREAM, lt, dk)}</svg></div>'
                f'<div class="a" style="left:28px;right:28px;top:338px"><div style="font-size:33px;color:{lt}">{t}</div><div class="K" style="font-size:66px;margin-top:4px;white-space:nowrap">{n}</div><div style="font-size:34px;line-height:1.22;margin-top:14px;color:#E5DCC6">{d}</div></div>'
                f'<div class="a" style="left:0;right:0;bottom:0;padding:15px 28px;font-size:33px;font-weight:700;background:{GOLD if live else "rgba(0,0,0,.42)"};color:{NIGHT if live else CREAM}">{st}</div>{f"<div class=a style=inset:0;background:{NIGHT};opacity:.52></div>" if used else ""}</div>')
    return f"""<div class="board" id="ft-powers" style="background:radial-gradient(80% 50% at 50% 20%,#1B3A44,{NIGHT})">
  <div class="a" style="left:50px;top:62px"><div class="K" style="font-size:150px">Fort powers</div><div style="font-size:38px;line-height:1.28;margin-top:20px;width:940px">Some forts come with a power. Hold the fort and the card is yours. <span class="gd">Each one works once, then it is gone.</span></div></div>
  <div class="a" style="left:50px;top:380px;display:grid;grid-template-columns:480px 480px;gap:24px 20px">{out}</div>
  <div class="a row" style="left:50px;right:50px;bottom:62px;height:112px;background:{GOLD};color:{NIGHT};justify-content:center;font-size:46px;font-weight:700">Play the shield tonight</div>
  <div class="tag">Mockup</div></div>"""


def seal(w, broken=False):
    p = '<path d="M100 6 Q128 2 146 20 Q176 26 182 54 Q202 76 192 104 Q196 134 172 152 Q160 180 130 184 Q104 204 78 190 Q46 192 32 166 Q6 150 10 118 Q-4 90 14 66 Q18 34 48 26 Q70 2 100 6Z" fill="#B3271E"/><circle cx="100" cy="98" r="68" fill="#8E1B14"/><circle cx="100" cy="98" r="60" fill="#C43A2E"/>'
    g = f'<g transform="translate(62 50) scale(.82)">{F.glyph(ME)}</g>'
    cr = '<path d="M96 -4 L112 40 L88 74 L116 112 L92 150 L108 206" fill="none" stroke="#1A0806" stroke-width="9"/>' if broken else ""
    return f'<svg viewBox="-6 -6 212 212" width="{w}" style="display:block;filter:drop-shadow(0 9px 0 rgba(0,0,0,.35))">{p}{g}{cr}</svg>'


def bet():
    BET = f'<div class="a" style="right:40px;top:-14px">{seal(226)}</div>'
    ms = [("Match 1", "Drawn at random", 0), ("Match 2", "A pair on the same result as you", 0), ("Match 3", "Your last before the knockouts", 1)]; out = ""
    for n, d, on in ms:
        out += (f'<div style="position:relative;height:206px;margin-top:20px;background:{"#F3E3C0" if on else "#1B2F31"};color:{"#2A1C10" if on else CREAM}"><div class="a" style="left:44px;top:42px"><div class="K" style="font-size:82px">{n}</div><div style="font-size:36px;margin-top:12px;opacity:.82">{d}</div></div>'
                f'{BET if on else '<div class="a hole" style="right:62px;top:46px;width:112px;height:112px;border-radius:50%"></div>'}</div>')
    return f"""<div class="board" id="ft-bet" style="background:radial-gradient(90% 46% at 50% 12%,{DK},{NIGHT})">
  <div class="a" style="left:50px;top:66px;z-index:3"><div class="K" style="font-size:176px;text-shadow:0 8px 0 {DK}">Secret bet</div><div style="font-size:39px;line-height:1.28;margin-top:22px;width:900px">Pick one of your first three matches to count double for your houses. Nobody sees it until it is played.</div></div>
  <div class="a row" style="left:50px;right:50px;top:440px;gap:24px">{head("Majdi", 132)}{head("Qusai", 132)}<div style="padding-left:8px"><div class="K" style="font-size:66px">Majdi & Qusai</div><div style="font-size:35px;margin-top:8px"><span style="color:{LT}">Nizwa</span> and <span style="color:{H["NAKHAL"][2]}">Nakhal</span>, playing together</div></div></div>
  <div class="a" style="left:50px;right:50px;top:596px">{out}</div>
  <div class="a" style="left:50px;right:50px;top:1322px;display:grid;grid-template-columns:1fr 1fr;gap:18px"><div style="background:#163A1F;padding:28px 32px"><div class="K" style="font-size:58px;color:{H["NAKHAL"][2]}">Win it</div><div style="font-size:35px;line-height:1.26;margin-top:12px">Each of your houses gets 3 extra points.</div></div><div style="background:{DK};padding:28px 32px"><div class="K" style="font-size:58px;color:{LT}">Lose it</div><div style="font-size:35px;line-height:1.26;margin-top:12px">The extra points go to the pair that beat you.</div></div></div>
  <div class="a" style="left:50px;right:50px;top:1596px;font-size:35px;line-height:1.3;text-align:center" class="mut">Your own points and the prizes never change with a bet.</div>
  <div class="a row" style="left:50px;right:50px;bottom:88px;height:128px;background:{GOLD};color:{NIGHT};justify-content:center;font-size:50px;font-weight:700">Seal the bet on match 3</div>
  <div class="tag">Mockup</div></div>"""


def reveal():
    a, b = "Majdi", "Qusai"; hs = (ME, "NAKHAL")
    bn = "".join(f'<div style="flex:1;background:{H[h][0]};padding:30px 0 28px;color:{F.ink(h)}"><div class="row" style="justify-content:center;gap:26px">{crest(h, 104)}<div><div style="font-size:44px">{h.title()}</div><div class="K" style="font-size:132px">+3</div></div></div></div>' for h in hs)
    return f"""<div class="board" id="ft-reveal" style="background:radial-gradient(80% 50% at 50% 42%,#7A4A12,#2A1408 62%,{NIGHT})"><div class="torch" style="left:40px;top:320px;width:1000px;height:1000px"></div>
  <div class="a" style="left:0;right:0;top:70px;text-align:center;z-index:6;font-size:48px">Match 3, court 2. Majdi and Qusai had a</div>
  <div class="K a" style="left:0;right:0;top:146px;text-align:center;font-size:228px;z-index:2;text-shadow:0 10px 0 #5A2A0C">Secret bet</div>
  <img class="a" src="{F.cutout(b, 800)}" style="right:-70px;top:480px;width:700px;z-index:3"><img class="a" src="{F.cutout(a, 800)}" style="left:-60px;top:470px;width:720px;z-index:4">
  <div class="a" style="left:0;right:0;top:1000px;bottom:0;z-index:5;background:linear-gradient(transparent,{NIGHT} 30%)"></div>
  <div class="a" style="left:405px;top:1010px;z-index:7">{seal(270, True)}</div>
  <div class="a" style="left:0;right:0;top:1296px;z-index:7;text-align:center"><div class="K" style="font-size:190px;color:{GOLD};text-shadow:0 9px 0 #5A2A0C">It paid off</div><div style="font-size:42px;margin-top:20px">Extra points for both of their houses</div></div>
  <div class="a" style="left:50px;right:50px;bottom:76px;z-index:7;display:flex;gap:18px">{bn}</div>
  <div class="tag">Mockup, result invented</div></div>"""


html = "<!doctype html><html><head><meta charset='utf-8'><style>" + F.CSS + ".hole{border:5px dashed #4E6664}</style></head><body>" + vote() + powers() + bet() + reveal() + "</body></html>"
open(os.path.join(F.SP, "showdown", "showdown-mock.html"), "w").write(html)
