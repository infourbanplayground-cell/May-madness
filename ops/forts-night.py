# -*- coding: utf-8 -*-
"""FORTS: one Saturday on four courts, as a picture. python3 ops/forts-night.py <out.html>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import font_bundle
C = dict(Nizwa="#C9402F", Bahla="#D9931A", Jabrin="#2F86AE", Nakhal="#3F8C4C", Rustaq="#7A4E8C", Sohar="#2E3F5C")
S = [[("Nizwa", "Sohar", 3), ("Bahla", "Rustaq", 1)], [("Bahla", "Rustaq", 2), ("Jabrin", "Nakhal", 2)], [("Jabrin", "Nakhal", 1), ("Nizwa", "Rustaq", 3)], [("Sohar", "Nakhal", 3), ("Bahla", "Jabrin", 1)],
     [("Bahla", "Jabrin", 2), ("Nizwa", "Nakhal", 2)], [("Nizwa", "Nakhal", 1), ("Rustaq", "Jabrin", 3)], [("Sohar", "Bahla", 3)]]
T = ["9:00", "9:23", "9:46", "10:09", "10:32", "10:55", "11:18"]
n = {}; 
for s in S:
    for a, b, k in s: n[a] = n.get(a, 0) + k; n[b] = n.get(b, 0) + k
assert set(n.values()) == {9} and all(len(s) <= 2 and sum(x[2] for x in s) <= 4 for s in S)
cell = lambda a, b: f'<td><div><b style="background:{C[a]}">{a}</b><b style="background:{C[b]}">{b}</b></div></td>'
rows = "".join(f"<tr><th>{t}</th>" + "".join(cell(a, b) * k for a, b, k in s) + "<td class=e>free</td>" * (4 - sum(x[2] for x in s)) + "</tr>" for t, s in zip(T, S))
open(sys.argv[1], "w").write(f"""<!doctype html><meta charset=utf-8><style>{font_bundle.bundle()}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1920px;background:#F4EBD8;color:#1E1A16;font-family:Archivo,sans-serif;padding:60px 48px;display:flex;flex-direction:column;justify-content:space-between}}
h1{{font-size:84px;font-weight:900;letter-spacing:-.02em;line-height:1}}p{{font-size:35px;font-weight:500;margin-top:14px;line-height:1.3}}
table{{width:100%;border-spacing:10px;table-layout:fixed;margin:0 -10px;width:1004px}}thead th{{font-size:29px;font-weight:700;padding-bottom:4px}}th:first-child{{width:132px;text-align:left}}tbody th{{font-size:42px;font-weight:900}}
td div{{border-radius:14px;overflow:hidden}}td b{{display:block;color:#fff;font-size:33px;font-weight:800;text-align:center;padding:24px 0 23px}}.e{{text-align:center;font-size:29px;color:#7B705F;border:3px dashed #CDBF9F;border-radius:14px}}
ul{{list-style:none;padding:0;display:grid;gap:14px}}li{{font-size:35px;font-weight:600;line-height:1.25}}</style>
<div><h1>One Saturday night</h1><p>Each box is one match: 2 players against 2 players.</p></div>
<table><thead><tr><th></th><th>Court 1</th><th>Court 2</th><th>Court 3</th><th>Court 4</th></tr></thead><tbody>{rows}</tbody></table>
<ul><li>Every team plays 3 other teams.</li><li>3 matches against each. Win 2, take a fort.</li><li>Every match is 20 minutes. Last buzzer 11:38 PM.</li></ul>""")
