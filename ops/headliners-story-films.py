# -*- coding: utf-8 -*-
"""HEADLINERS: the four launch stories as short films (owner, 22 Dec 2026). The boards are the
approved stills from headliners-stories.py; this only moves their parts, and every film ENDS on
its still (the recorder compares the last frame with the PNG). Movement is a pure function of t.

  python3.13 ops/headliners-stories.py && node ops/render-headliners.mjs stories
  python3.13 ops/headliners-story-films.py && python3.13 ops/headliners-story-music.py
  for i in 1 2 3 4; do node ops/record-headliners-stories.mjs $i & done; wait
Film 4 NAMES THE GENRE: not before Sun 3 Jan, 12 noon.
"""
import importlib.util, json, os
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("st", os.path.join(HERE, "ops", "headliners-stories.py")); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
c = X.c
# seconds; the music reads the same table
CUES = {"bpm": 100,
        "1": {"dur": 9.0, "stop": 2.4, "words": [1.8, 2.4], "date": 3.6},
        "2": {"dur": 10.8, "line": [1.2, 1.8], "tiles": [2.4 + .3 * i for i in range(10)], "foot": [5.4, 6.0], "wave": 7.2},
        "3": {"dur": 12.0, "names": [.9 + .3 * i for i in range(7)], "yours": 3.0, "out": 3.6, "head": [4.2, 4.8], "tracks": [5.4, 6.0, 6.6, 7.2]},
        "4": {"dur": 9.6, "write": -.35, "band": 1.2, "men": [1.8, 2.4, 3.0, 3.6], "stamp": 4.8, "strap": 6.0, "foot": 6.6},
        "5": {"dur": 9.0, "stop": 3.6, "words": [3.6, 4.2, 4.8]},
        "6": {"dur": 12.0, "rows": [2.4 + .45 * i for i in range(10)], "line": 1.5}}


def rock():
    """The gig poster with every player as his own layer."""
    layers = ""
    for n, x, y, h in (("Zak", 330, 300, 236), ("Qusai", 760, 292, 246), ("Hamza", 960, 430, 262), ("Hassan Salhi", 160, 440, 262)):
        q = Image.new("RGBA", (1080, 1300), (0, 0, 0, 0)); c.place(q, n, x, y, h)
        layers += f'<img class="man" src="{c.b64(c.halftone(q, 9, "#0C0B0A", 32, .72, X.PAPER), "WEBP", quality=90)}" style="position:absolute;left:0;top:0;width:1080px;transform-origin:{x}px {y + 300}px">'
    h = X.rock(); a = h.index('<img class="a" src="'); z = h.index(">", a) + 1
    return h[:a] + '<div class="a" id="men" style="left:0;top:270px;width:1080px;height:1300px;-webkit-mask-image:linear-gradient(#000 0 760px,transparent 860px)">' + layers + "</div>" + h[z:]


JS = r"""
const C=__CUES__,$=(s,r=document)=>[...r.querySelectorAll(s)],cl=v=>Math.max(0,Math.min(1,v)),B=60/C.bpm;
const out=v=>1-Math.pow(1-cl(v),3),back=v=>{v=cl(v)-1;return 1+2.4*v*v*v+1.4*v*v},p=(t,a,d)=>cl((t-a)/d);
const rnd=(a,b)=>{const x=Math.sin(a*127.1+b*311.7)*43758.5453;return x-Math.floor(x)};
const beat=(t,k=7)=>{const u=(t%B)/B;return Math.exp(-u*k)};
const F={};
// the bars sit low until "turn it up", then the level climbs with the music
F[1]=()=>{const b=$('#story-1-teaser')[0],R=$('rect',b),H=R.map(r=>+r.getAttribute('height')),big=b.children[1],date=b.children[2],c=C[1];
 big.innerHTML=big.innerHTML.split(/<br>/i).map(x=>`<span style="display:block;white-space:nowrap">${x}</span>`).join('');const W=[...big.children];
 return t=>{const live=1-p(t,7.6,1.0),lv=.16+.10*p(t,0,c.words[1])+.78*out(p(t,c.words[1],2.4));
  R.forEach((r,i)=>{const w=.5+.5*Math.sin(t*(4+rnd(i,2)*6)+i*2.1),h=(100+540*w+150*beat(t+rnd(i,5)*.08,4))*lv,v=H[i]*(1-live)+Math.max(26,h)*live;r.setAttribute('height',v);r.setAttribute('y',1920-v)});
  W.forEach((e,i)=>{const a=c.words[i],u=out(p(t,a,.16));e.style.visibility=t<a?'hidden':'';e.style.transformOrigin='0 50%';e.style.transform=`scale(${(1.35-.35*u)*(1+.014*beat(t)*live*(t>a+.6))})`});
  const u=out(p(t,c.date,.35));date.style.visibility=t<c.date?'hidden':'';date.style.clipPath=`inset(-10% ${(1-u)*100}% -10% 0)`}};
F[2]=()=>{const b=$('#story-2-announcement')[0],L=$('.eqi span',b),lv=L.map(e=>+e.style.transform.match(/[\d.]+/)[0]),k=[...b.children],line=k[1],K=k.slice(2,12),foot=k[12],c=C[2];
 const sp=e=>{e.innerHTML=e.innerHTML.split(/<br>/i).map(x=>`<span style="display:block">${x}</span>`).join('');return[...e.children]},S=sp(line),D=sp(foot),bg=K.map(e=>[e.style.background,e.style.color]);
 K.forEach(e=>{e.innerHTML=`<span style="display:block">${e.textContent}</span>`;e.style.overflow='hidden'});
 const wipe=(e,a,t)=>{const u=out(p(t,a,.4));e.style.visibility=t<a?'hidden':'';e.style.clipPath=`inset(-10% ${(1-u)*100}% -10% 0)`};
 return t=>{const live=1-p(t,9.0,1.4),up=.3+.7*out(p(t,0,.8));
  L.forEach((e,i)=>{const w=.5+.5*Math.sin(t*(5+rnd(i,1)*5)+i*1.7),d=(.42+.62*w)*(.7+.42*beat(t+i*.02,4)),v=lv[i]*(1-live)+Math.min(1.04,d)*live;e.style.transform=`scaleY(${Math.max(.03,v*up)})`});
  S.forEach((e,i)=>wipe(e,c.line[i],t));D.forEach((e,i)=>wipe(e,c.foot[i],t));
  // each tile comes up like a level bar; later a wave turns them over
  K.forEach((e,i)=>{const a=c.tiles[i],u=back(p(t,a,.34)),g=(t-c.wave-i*.15)/.5,f=g>0&&g<1?g:0,s=f?Math.abs(Math.cos(f*Math.PI*2)):1,sw=f>.25&&f<.75;e.style.visibility=t<a?'hidden':'';e.style.transformOrigin=f?'50% 50%':'50% 100%';e.style.transform=f?`scaleX(${s})`:`scaleY(${u})`;
   const o=bg[i];e.style.background=sw?o[1]:o[0];e.style.color=sw?o[0]:o[1];e.firstChild.textContent=sw?'?':i+1})}};
F[3]=()=>{const b=$('#story-3-how-it-works')[0],k=[...b.children],c=C[3],w=document.createElement('div');
 // disc, grooves, sheen, label, (nothing), hole, then the sleeve, two lines, the track list
 const hole=k[4],cov=k[5],h1=k[6],h2=k[7],list=k[8],R=$('.row',list);w.style.cssText='position:absolute;inset:0';b.insertBefore(w,cov);w.append(k[0],k[1],k[2],k[3]);
 const sp=document.createElement('div');sp.style.cssText='position:absolute;inset:0;transform-origin:706px 560px';sp.innerHTML='';w.append(sp,hole);
 const pic=cov.querySelector('img'),nm=cov.querySelector('.n'),N=['Hassan & Zak','Mahdi & Ali','Faris & Qusai','Aamir & Aimen','KB7 & Ibrahim','Hamza & Khalil','Riyadh & Talal'];
 const W=x=>{nm.textContent=x;nm.style.fontSize='134px';nm.style.display='inline-block';nm.style.right='auto';const q=nm.offsetWidth;nm.style.display='';nm.style.right='0';return Math.min(134,Math.floor(134*600/q))};let fs=N.map(W);nm.textContent='Your names';nm.style.fontSize='134px';
 return t=>{const u=.55+.45*back(p(t,0,.5));cov.style.transform=`translateY(${(1-u)*-160}px) rotate(${-2.5-(1-u)*9}deg) scale(${t>=c.yours?1+.03*Math.exp(-(t-c.yours)*6):1})`;
  pic.style.transform=`translateY(${(1-out(p(t,.45,.5)))*560}px)`;
  let i=-1;c.names.forEach((a,j)=>{if(t>=a)i=j});nm.style.visibility=i<0?'hidden':'';if(t>=c.yours){nm.textContent='Your names';nm.style.fontSize='134px'}else if(i>=0){nm.textContent=N[i];nm.style.fontSize=fs[i]+'px'}nm.style.lineHeight='134px';
  const o=out(p(t,c.out,.8));w.style.transform=`translateX(${(1-o)*-320}px)`;w.style.visibility=t<c.out?'hidden':'';
  const live=1-p(t,10.0,1.5);sp.style.transform=`rotate(${200*(t-c.out)}deg)`;sp.style.opacity=live;k[2].style.transform=`rotate(${11*Math.sin(t*5.2)*live}deg)`;
  [h1,h2].forEach((e,j)=>{const a=c.head[j],v=out(p(t,a,.32));e.style.visibility=t<a?'hidden':'';e.style.clipPath=`inset(-10% ${(1-v)*100}% -10% 0)`;e.style.transform=`translateX(${(1-v)*-60}px)`});
  R.forEach((e,j)=>{const a=c.tracks[j],v=out(p(t,a,.32));e.style.visibility=t<a?'hidden':'';e.style.transform=`translateY(${(1-v)*34}px)`;e.style.opacity=v})}};
F[4]=()=>{const b=$('#story-4-reveal-rock')[0],k=[...b.children],c=C[4],[paper,svg,wr,men,rk,strap,foot]=k,M=$('.man',men);
 const stage=document.createElement('div');stage.style.cssText='position:absolute;inset:0;transform-origin:540px 960px';b.append(stage);stage.append(...k);
 return t=>{const live=1-p(t,8.4,.6),n=Math.floor(t*8),j=live>0?1:0,hits=[...c.men.map(a=>[a,7]),[c.stamp,20],[c.strap,6]];let sx=0,sy=0;hits.forEach(([a,g],i)=>{const d=t-a-.1;if(d>=0&&d<.35){const e=g*Math.pow(1-d/.35,2),m=Math.floor(t*30);sx+=e*(rnd(m,i)*2-1);sy+=e*(rnd(i,m)*2-1)}});
  stage.style.transform=`translate(${sx}px,${sy}px) scale(1.0)`;
  wr.style.clipPath=`inset(-20% ${100-100*p(t,c.write,.7)}% -20% 0)`;
  svg.style.clipPath=`inset(0 ${100-100*out(p(t,c.band,.45))}% 0 0)`;
  M.forEach((e,i)=>{const a=c.men[i],u=out(p(t,a,.16)),q=j*(rnd(n,i+4)*2-1);e.style.visibility=t<a?'hidden':'';e.style.transform=`translate(${q*2.2}px,${j*(rnd(i+9,n)*2-1)*1.6}px) scale(${1.28-.28*u}) rotate(${(1-u)*(i%2?7:-7)+q*.35}deg)`});
  const u=out(p(t,c.stamp,.14));rk.style.visibility=t<c.stamp?'hidden':'';rk.style.transform=`rotate(${-6+j*(rnd(n,77)*2-1)*.5}deg) scale(${1.9-.9*u})`;rk.style.opacity=Math.min(1,.3+u);
  const s=out(p(t,c.strap,.3));strap.style.visibility=t<c.strap?'hidden':'';strap.style.clipPath=`inset(0 ${(1-s)*100}% 0 0)`;foot.style.visibility=t<c.foot?'hidden':''}};
F[5]=()=>{const b=$('#story-1b-record')[0],k=[...b.children],ti=k[0],w=document.createElement('div'),sp=document.createElement('div');
 w.style.cssText='position:absolute;inset:0;transform-origin:540px 1050px';sp.style.cssText=w.style.cssText;b.append(w);w.append(k[1],k[2],k[3],k[4],sp,k[7]);sp.append(k[5],k[6]);const sheen=k[3];
 ti.innerHTML=ti.textContent.split(' ').map(x=>`<span style="display:inline-block">${x}</span>`).join(' ');const ws=[...ti.children],c=C[5];
 return t=>{const s=1-p(t,0,c.stop),rot=-900*s*s*s,z=1+1.9*(1-out(p(t,.3,c.stop-.3))),live=1-p(t,7.2,1.2);
  const nod=t>c.stop?9*live*Math.sin((t-c.stop)*Math.PI/B)*Math.min(1,(t-c.stop)/.6):0;
  w.style.transform=`scale(${z*(t>c.stop?1+.012*beat(t-c.stop)*live:1)})`;sp.style.transform=`rotate(${rot+nod}deg)`;
  sheen.style.transform=`rotate(${(t>c.stop?nod*.5:-14*Math.sin(t*5)*s)}deg)`;
  ws.forEach((e,i)=>{const u=back(p(t,c.words[i],.42));e.style.transform=`translateY(${(1-u)*330}px)`;e.style.visibility=t<c.words[i]?'hidden':''})}};
F[6]=()=>{const b=$('#story-2b-dates')[0],L=$('.eqi span',b),lv=L.map(e=>+e.style.transform.match(/[\d.]+/)[0]),line=b.children[2],R=$('.row',b),last=b.children[3].lastElementChild,c=C[6],G='ABCDEFGHKLMNOPRSTUXYZ#&%!';
 line.innerHTML=line.innerHTML.split(/(?<=\.) /).map(x=>`<span>${x}</span>`).join(' ');const S=[...line.children];
 const Q=R.map(r=>r.lastElementChild);Q.forEach(q=>{q.style.whiteSpace='nowrap'});
 return t=>{const live=1-p(t,9.6,1.6),up=.3+.7*out(p(t,0,.8));
  L.forEach((e,i)=>{const w=.5+.5*Math.sin(t*(5+rnd(i,1)*5)+i*1.7),d=(.42+.62*w)*(.7+.42*beat(t+i*.02,4)),v=lv[i]*(1-live)+Math.min(1.04,d)*live;e.style.transform=`scaleY(${Math.max(.03,v*up)})`});
  S.forEach((e,i)=>{e.style.opacity=t>=c.line+i*.3?1:0});
  R.forEach((r,i)=>{const a=c.rows[i],u=out(p(t,a,.3));r.style.visibility=t<a?'hidden':'';r.style.transform=`translateX(${(1-u)*-120}px)`;r.style.clipPath=`inset(0 ${(1-u)*100}% 0 0)`;
   const n=Math.floor((t-a)*15);Q[i].textContent=[0,1,2,3,4].map(j=>(t-a)>.35+j*.11?'?':G[Math.floor(rnd(n*7+j,i+3)*G.length)]).join('');
   const g=(t-7.8-i*.09),h=g>0&&g<.36?Math.sin(g/.36*Math.PI):0;Q[i].style.color=h>.3?'#FF4A14':''});
  last.style.visibility=t<c.rows[9]+.2?'hidden':''}};
window.__go=async i=>{for(const f of document.fonts)await f.load();await document.fonts.ready;await Promise.all([...document.images].map(x=>x.decode()));
 for(const e of $('.eq')){const k=e.firstElementChild;k.style.transform=`scaleX(${+e.dataset.w/k.scrollWidth})`}
 $('.board').forEach((e,j)=>{if(j!==i-1)e.remove()});window.__seek=F[i]();window.__dur=C[i].dur;return[C[i].dur,$('.board')[0].id]};
"""

if __name__ == "__main__":
    css = X.I.L.k.CSS
    open(os.path.join(c.SP, "headliners-films.html"), "w").write(f"<!doctype html><meta charset='utf-8'><style>{css}</style>" + X.teaser() + X.tour() + X.album() + rock() + X.record() + X.dates() + "<script>" + JS.replace("__CUES__", json.dumps(CUES)) + "</script>")
    json.dump(CUES, open(os.path.join(c.SP, "headliners-films.json"), "w")); print("films written")
