# -*- coding: utf-8 -*-
"""The FORTS opportunity cost analysis, three pages. Every figure is computed by forts-economics.py. python3 ops/forts-analysis.py <out.html>"""
import os, sys
from importlib import import_module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import font_bundle; E = import_module("forts-economics"); F = E.fmt
B, R, INK, SUB, G = "#257de0", "#dc3c3d", "#191919", "#666666", "#e4e4e4"
n = lambda v: f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(round(v)):,}"; k = lambda v: f"{round(v):,}"
best, mid, now, two = F(8, 6, 4, 15), F(8, 6, 4, 20), F(6, 6, 4, 20), F(4, 4, 2, 20); soc = dict(keep=5 * (32 * 7 - 28 - 16), opp=5 * 4 * 32); soc["net"] = soc["keep"] - soc["opp"]
rows = [("8 teams, 15 min", "48 players, 4 courts, ends 11:39", best), ("Normal social night", "32 players at 7, about 4 hours", soc), ("8 teams, 20 min", "48 players, 4 courts, ends 12:24", mid), ("6 teams, 15 min", "36 players, 4 courts, ends 11:03", F(6, 6, 4, 15)), ("6 teams, 20 min", "36 players, 4 courts. The plan so far", now), ("4 teams, 2 courts", "16 players (4 a team), ends 11:15", two)]
def bars():
    o, X0, S = "", 490, .72
    for i, (a, b, r) in enumerate(rows):
        y = i * 84; v = r["net"]; w = abs(v) * S; x = X0 if v >= 0 else X0 - w
        o += f'<text x="0" y="{y+30}" class="l">{a}</text><text x="0" y="{y+55}" class="s">{b}</text><path d="' + (f'M{x} {y+16}h{w-4:.0f}a4 4 0 0 1 4 4v22a4 4 0 0 1 -4 4h-{w-4:.0f}z" fill="{B}"' if v >= 0 else f'M{X0} {y+16}h-{w-4:.0f}a4 4 0 0 0 -4 4v22a4 4 0 0 0 4 4h{w-4:.0f}z" fill="{R}"') + f'/><text x="{x+w+12 if v>=0 else X0+12}" y="{y+41}" class="v">{n(v)}</text>'
    return f'<svg viewBox="0 0 788 {len(rows)*84}" width="788"><line x1="{X0}" x2="{X0}" y1="4" y2="{len(rows)*84-14}" stroke="#999" stroke-width="1.5"/>{o}</svg>'
def lines():
    O = [.5, .6, .7, .8, .9, 1]; X = lambda o: 70 + (o - .5) * 2 * 520; Y = lambda v: 250 - v * .44; S = [("8 teams, 15 min", B, 6, 15, 8), ("6 teams, 20 min", "#f47230", 6, 20, 6)]; o = ""
    for v in (-200, 0, 200, 400): o += f'<line x1="70" x2="590" y1="{Y(v)}" y2="{Y(v)}" stroke="{"#888" if v == 0 else G}" stroke-width="{1.6 if v == 0 else 1}"/><text x="58" y="{Y(v)+6}" text-anchor="end" class="s">{n(v)}</text>'
    for q in O: o += f'<text x="{X(q)}" y="375" text-anchor="middle" class="s">{q:.0%}</text>'
    o += f'<line x1="{X(.8)}" x2="{X(.8)}" y1="20" y2="350" stroke="#999" stroke-dasharray="4 5"/><text x="{X(.8)}" y="14" text-anchor="middle" class="s">you: 80%</text>'
    for a, c, s, mn, T in S:
        P = [(X(q), Y(F(T, s, 4, mn, occ=q)["net"])) for q in O]; o += f'<path d="M' + "L".join(f"{x:.0f} {y:.0f}" for x, y in P) + f'" fill="none" stroke="{c}" stroke-width="3"/>' + f'<circle cx="{P[3][0]}" cy="{P[3][1]}" r="6.5" fill="{c}" stroke="#fff" stroke-width="2"/><text x="604" y="{P[-1][1]+7:.0f}" class="l" style="font-size:22px">{a}</text>'
    return f'<svg viewBox="0 0 788 384" width="788">{o}</svg>'
def share():
    o = ""
    for i, T in enumerate((4, 6, 8, 10)):
        p = F(T, 6, 4, 15)["share"]; y = i * 50; w = p * 470; o += f'<text x="0" y="{y+28}" class="l">{T} teams</text><rect x="130" y="{y+8}" width="470" height="26" rx="4" fill="{G}"/><path d="M130 {y+8}h{w-4:.0f}a4 4 0 0 1 4 4v18a4 4 0 0 1 -4 4h-{w-4:.0f}z" fill="{B}"/><text x="614" y="{y+29}" class="v" style="font-size:24px">{p:.0%}</text>'
    return f'<svg viewBox="0 0 788 200" width="788">{o}</svg>'
tr = lambda *c: "<tr>" + "".join(f"<td>{x}</td>" for x in c) + "</tr>"; L = [round(E.lost(c) * 10) for c in (1, 2, 3, 4)]; c8 = F(8, 6, 4, 15)
seats = int(best["net"] // 7)
pg = lambda t, b, i: f'<section><h1>{t}</h1>{b}<footer>FORTS, Urban Playground. All figures in OMR for five Saturdays.<span>{i} / 3</span></footer></section>'
H = f"""<!doctype html><html lang=en><meta charset=utf-8><title>FORTS: opportunity cost and best format</title><style>{font_bundle.bundle()}
@page{{size:900px 1400px;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font-family:Archivo,sans-serif;color:{INK};background:#fff;width:900px}}section{{width:900px;height:1400px;padding:56px;position:relative;page-break-after:always;overflow:hidden}}section:last-child{{page-break-after:auto}}
h1{{font-size:46px;font-weight:800;line-height:1.1;letter-spacing:-.01em;margin-bottom:18px;text-wrap:balance}}h2{{font-size:29px;font-weight:800;margin:36px 0 10px}}p,li{{font-size:23px;line-height:1.42}}p+p{{margin-top:10px}}b{{font-weight:700}}ul,ol{{padding-left:28px;display:grid;gap:8px}}
.l{{font-size:24px;font-weight:700;fill:{INK}}}.s{{font-size:18px;fill:{SUB}}}.v{{font-size:27px;font-weight:800;fill:{INK}}}svg{{display:block;margin-top:14px;font-family:Archivo}}
table{{border-collapse:collapse;width:100%;font-size:22px;margin-top:8px}}td,th{{padding:10px 8px;border-bottom:1px solid {G};text-align:right;font-variant-numeric:tabular-nums}}td:first-child,th:first-child{{text-align:left;padding-left:0}}th{{font-weight:600;color:{SUB};font-size:19px}}.t td{{font-weight:800;border-top:2px solid {INK}}}
footer{{position:absolute;left:56px;right:56px;bottom:34px;font-size:17px;color:{SUB};display:flex;justify-content:space-between}}</style>
""" + pg("Run eight teams of six, with 15-minute matches", f"""<p>That format leaves <b>{k(best['net'])} OMR more</b> than keeping the courts for normal bookings. The six-team plan we had loses {k(-now['net'])}.</p>
<h2>Better or worse than normal bookings</h2>{bars()}
<h2>The best format in numbers</h2><table>{tr("48 players pay 30 for the month", k(best['inc']))}{tr("Winning team: 6 players, 75 each", "−450")}{tr("Second team: 6 players, 30 each", "−180")}{tr("Bookings given up: 65 court hours, 80% full, at 10", "−" + k(best['opp']))}<tr class=t><td>Left over bookings</td><td>{n(best['net'])}</td></tr></table>
<p style="margin-top:16px">Per court hour, FORTS earns {best['hour']:.1f} and bookings earn 8.0.</p>
<p><b>Not counted:</b> staff, balls, café sales, sponsors, trophies. The normal social night uses HEADLINERS prices and prizes; its four hours are an estimate.</p>""", 1) + pg("Why: the prizes are fixed, so more teams pay for them", f"""<p>The top two teams always cost 630, however many teams play. With more teams, prizes take a smaller share of the entry money.</p>
<h2>Share of entry money that goes to prizes</h2>{share()}
<h2>What you give up each hour</h2><table><tr><th>Courts blocked</th><th>1</th><th>2</th><th>3</th><th>4</th></tr>{tr("Bookings lost an hour, OMR", *L)}</table>
<p style="margin-top:12px">The first court is cheap, because some customers move to a court that is still free. Blocking all four loses everyone.</p>
<h2>If Saturdays are quieter or busier than 80%</h2>{lines()}
<p>Eight teams stay ahead even when every court would have been booked. Six teams only pay when Saturdays are less than about 70% full.</p>""", 2) + pg("What to do, and what could change the answer", f"""<h2 style="margin-top:8px">The format</h2><ul><li>Eight teams of six. Everyone plays three matches every Saturday.</li><li>Each team plays three battles a night. Best of three matches takes a fort.</li><li>First match 9:00 PM, last buzzer {best['end']} PM, on all four courts.</li><li>Three rounds of 54 minutes. Each round finishes together, so everyone sees the map change.</li></ul>
<h2>Decide on 31 January by sign-ups</h2><table><tr><th>Paid players</th><th>Play</th><th>Against bookings</th></tr>{tr("48 or more", "8 teams, 15 min", n(best['net']))}{tr("36 to 47", "6 teams, 15 min, second place 15 each", n(F(6,6,4,15,w2=15)['net']))}{tr("Fewer than 36", "Don't run it; keep the bookings", "0")}</table>
<h2>What moves the result most</h2><table><tr><th>Change (eight teams, 15 min)</th><th>Against bookings</th></tr>{tr("Entry 25 instead of 30", n(F(8,6,4,15,entry=25)['net']))}{tr("Entry 35 instead of 30", n(F(8,6,4,15,entry=35)['net']))}{tr("20-minute matches", n(mid['net']))}{tr("Courts rent at 12 an hour, not 10", n(F(8,6,4,15,rate=12)['net']))}{tr("Each team sponsor at 75", "+75 more")}</table>
<h2>Risks</h2><ul><li><b>Players skipping Monday or Wednesday.</b> Each lost place costs 7. After {seats} lost places in the month the gain is gone.</li><li><b>Shorter matches.</b> 45 minutes on court a night, not 60. Players should know before they pay.</li><li><b>48 people for all five Saturdays</b> is the hard part. Take the 30 up front and keep a reserve list.</li></ul>""", 3) + "</html>"
open(sys.argv[1], "w").write(H)
