# -*- coding: utf-8 -*-
"""HEADLINERS — a 13s moving preview: the equaliser wordmark, ten covers landing
one per beat in a pile, the big screen on two nights, the full wall.

  python3.13 ops/mock-headliners-film.py
  CUT=$SP/showdown/headliners.cut.json python3.13 build-soft-bed.py
  PAGE=headliners OUT=brand/themes-vol11/headliners/headliners-preview.mp4 node ops/record-showdown-anim.mjs
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("bo", os.path.join(HERE, "ops", "mock-headliners-boards.py"))
b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b)
from PIL import Image
D = os.path.join(b.c.V11, "headliners")
DUR, T0, STEP = 13.0, 2.0, .625
LOOK = [("#E1261C", "#0C0B0A", "250px Protest"), ("#3B0D1A", "#FFB23E", "210px Shrik"), ("#030E30", "#F6CE55", "230px Fraktur"), ("#0E8379", "#FFE14D", "230px Lalezar"),
        ("#07090A", "#C6FF1A", "118px Mich"), ("#1238C8", "#F3EFE4", "700 260px Jost"), ("#FF3E8A", "#FFFFFF", "270px Bagel"), ("#FF5A1F", "#2A0A2E", "240px Shrik"),
        ("#071A4A", "#FFFFFF", "270px Anton"), ("#1B1003", "#F5D98A", "italic 900 210px Bodoni")]
cv = "".join(f'<div class="cvr" style="position:absolute;left:60px;top:500px;z-index:{10 + i};box-shadow:0 26px 60px rgba(0,0,0,.45)">{b.cover(i, 960)}</div>' for i in range(10))
wd = "".join(f'<div class="wd n" style="position:absolute;left:0;right:0;top:150px;text-align:center;color:{k};font:{f};line-height:300px;z-index:40">{b.NIGHTS[i][0]}</div>'
             f'<div class="dt n" style="position:absolute;left:0;right:0;top:1540px;text-align:center;color:{k};font:700 60px Fam;z-index:40">{b.NIGHTS[i][3]}</div>' for i, (_, k, f) in enumerate(LOOK))
live = "".join(f'<img class="lv" src="{b.c.b64(Image.open(os.path.join(D, f"hl-live-{n}.png")).convert("RGB"), "JPEG", quality=90)}" style="position:absolute;inset:0;z-index:60">' for n in ("rock", "khaliji"))
html = f"""<!doctype html><meta charset='utf-8'><style>{b.CSS}#st{{position:relative;width:1080px;height:1920px;overflow:hidden}}</style><div id="st">
<div id="in" style="position:absolute;inset:0;background:{b.OR};z-index:50"><div class="a" style="left:40px;top:480px">{b.eq("#0B0B0C", 900)}</div><div class="a" style="left:0;right:0;top:1470px;text-align:center;font:700 62px Fam;letter-spacing:-.02em">Every night, a new sound</div></div>
{cv}{wd}{live}<div id="end" style="position:absolute;inset:0;z-index:70">{b.tour()}</div></div>{b.FIT}
<script>const BG={json.dumps([x[0] for x in LOOK])},T0={T0},ST={STEP};window.__dur={DUR};
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),eo=x=>1-Math.pow(1-cl(x),4),q=s=>[...document.querySelectorAll(s)];
const C=q('.cvr'),W=q('.wd'),Dt=q('.dt'),V=q('.lv'),st=document.getElementById('st');
window.__seek=t=>{{
  q('.eqi').forEach(e=>[...e.children].forEach((l,i)=>{{const v=.52+.48*Math.abs(Math.sin(t*(3.1+(i*37%11)*.23)+i*1.9))*(.75+.25*Math.sin(t*5.03+i));l.style.transform='scaleY('+v.toFixed(3)+')'}}));
  document.getElementById('in').style.transform='translateY('+(-1920*eo((t-T0+.12)/.3))+'px)';
  const k=Math.min(9,Math.floor((t-T0)/ST));st.style.background=BG[Math.max(0,k)];
  C.forEach((e,i)=>{{const u=(t-T0-i*ST)/.26,r=[-3,4,-5,3,-2,5,-4,2,-3,0][i];e.style.display=u>=0||i==0?'block':'none';const z=eo(u);e.style.transform=`translateY(${{(1-z)*1300}}px) rotate(${{r+(1-z)*14}}deg)`}});
  W.forEach((e,i)=>e.style.display=i==Math.max(0,k)?'block':'none');Dt.forEach((e,i)=>e.style.display=i==Math.max(0,k)?'block':'none');
  const L=T0+10*ST+.25;V.forEach((e,i)=>{{const a=L+i*1.05;e.style.display=t>=a?'block':'none';e.style.transform=`scale(${{1.12-.12*eo((t-a)/.35)}})`}});
  const E=L+2.15;const n=document.getElementById('end');n.style.display=t>=E?'block':'none';n.style.transform=`translateY(${{1920*(1-eo((t-E)/.4))}}px)`;
}};
Promise.all([...document.fonts].map(f=>f.load())).then(()=>Promise.all([...document.images].map(i=>i.decode()))).then(()=>{{__seek(0);window.__ready=1}});</script>"""
P = os.path.join(b.c.SP, "showdown")
open(os.path.join(P, "headliners.html"), "w").write(html)
json.dump({"dur": DUR, "bpm": 128, "wav": os.path.join(P, "headliners.wav")}, open(os.path.join(P, "headliners.cut.json"), "w"))
print("film page written")
