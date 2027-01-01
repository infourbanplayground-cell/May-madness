# -*- coding: utf-8 -*-
"""FORTS in one picture. python3 ops/forts-explain.py <out.html>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import font_bundle
css = next(getattr(font_bundle, n)() for n in ("bundle", "css", "font_css", "build") if callable(getattr(font_bundle, n, None)))
C = dict(Nizwa="#C9402F", Bahla="#D9931A", Jabrin="#2F86AE", Nakhal="#3F8C4C", Rustaq="#7A4E8C", Sohar="#2E3F5C")
fort = lambda c, s=46, x="": f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" style="{x}"><path fill="{c}" d="M2 22V7h3v2.4h2.6V7h2.8v2.4h3.2V7h2.8v2.4H19V7h3v15h-7.4v-4.6a2.6 2.6 0 0 0-5.2 0V22z"/></svg>'
man = lambda c, s=44: f'<svg width="{s*.62:.0f}" height="{s}" viewBox="0 0 15 24"><circle cx="7.5" cy="5" r="4.4" fill="{c}"/><path fill="{c}" d="M.6 24V16.4a6.9 6.9 0 0 1 13.8 0V24z"/></svg>'
pair = lambda c: f'<span class="pr">{man(c)}{man(c)}</span>'
row = lambda h, n, new=0, gone=0: f'<div class="fr"><b style="color:{C[h]}">{h}</b><span>' + "".join(fort(C[h], 50, "filter:drop-shadow(0 0 0 #1E1A16) drop-shadow(0 0 1px #1E1A16);transform:translateY(-10px)" if i >= n - new else "") for i in range(n)) + "".join(fort("#D8CDB6", 50) for _ in range(gone)) + f'</span><i>{n}</i></div>'
teams = "".join(f'<div class="tm" style="background:{c}">{fort("#fff", 56)}<b>{h}</b></div>' for h, c in C.items())
a, b = C["Nizwa"], C["Bahla"]
ms = "".join(f'<div class="mt"><em>Match {i+1}</em>{pair(a)}<u>v</u>{pair(b)}<strong style="background:{a if w else b}">{"Nizwa" if w else "Bahla"} wins</strong></div>' for i, w in enumerate((1, 0, 1)))
vs = "".join(f'<div class="tm" style="background:#fff;color:#1E1A16;font-size:30px;gap:10px"><b style="color:{a};font-size:31px">Nizwa</b>v<b style="color:{C[h]};font-size:31px">{h}</b></div>' for h in ("Bahla", "Jabrin", "Nakhal"))
ds = "".join(f"<div><b>{d}</b>{m}</div>" for d, m in ((6, "Feb"), (13, "Feb"), (20, "Feb"), (27, "Feb"), (6, "Mar")))
H = f"""<!doctype html><meta charset=utf-8><style>{css}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1920px;background:#F4EBD8;color:#1E1A16;font-family:Archivo,sans-serif;padding:60px 64px;display:flex;flex-direction:column;justify-content:space-between}}
h2{{font-size:50px;font-weight:900;letter-spacing:-.01em;display:flex;gap:20px;align-items:center;margin-bottom:22px;line-height:1.05}}h2 s{{text-decoration:none;background:#1E1A16;color:#F4EBD8;width:66px;height:66px;border-radius:50%;display:grid;place-items:center;font-size:38px;flex:none}}
.tms{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.tm{{color:#fff;border-radius:18px;padding:14px 0;display:flex;align-items:center;justify-content:center;gap:16px}}.tm b{{font-size:36px;font-weight:800}}
.mt{{display:grid;grid-template-columns:150px 110px 50px 110px 1fr;align-items:center;gap:22px;background:#fff;border-radius:14px;padding:13px 20px;margin-bottom:12px}}.mt em{{font-style:normal;font-size:29px;font-weight:600}}.mt u{{text-decoration:none;font-size:30px;font-weight:700;text-align:center}}.pr{{display:flex;gap:7px;justify-content:center}}
.mt strong{{color:#fff;border-radius:10px;padding:10px 0;text-align:center;font-size:31px;font-weight:800}}
.fr{{display:grid;grid-template-columns:150px 1fr 70px;align-items:center;margin:16px 0}}.fr b{{font-size:38px;font-weight:900}}.fr span{{display:flex;gap:10px}}.fr i{{font-style:normal;font-size:54px;font-weight:900;text-align:right}}
.ds{{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}}.ds div{{background:#1E1A16;color:#F4EBD8;border-radius:16px;text-align:center;padding:12px 0 16px;font-size:31px;font-weight:600}}.ds b{{display:block;font-size:64px;font-weight:900;line-height:1.05}}
p{{font-size:33px;line-height:1.3;font-weight:500}}</style>
<div><h2><s>1</s>Six teams, 6 players a team</h2><div class=tms>{teams}</div></div>
<div><h2><s>2</s>A battle is 3 matches</h2>{ms}</div>
<div><h2><s>3</s>Win 2 of 3, take 1 fort</h2><p>Every team starts with 6.</p>{row("Nizwa", 7, 1)}{row("Bahla", 5, 0, 1)}</div>
<div><h2><s>4</s>Each team: 3 battles a night</h2><div class=tms>{vs}</div></div>
<div><h2><s>5</s>5 Saturdays: most forts wins</h2><div class=ds>{ds}</div></div>"""
open(sys.argv[1], "w").write(H)
