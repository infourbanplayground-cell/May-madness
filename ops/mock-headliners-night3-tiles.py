"""The glaze: hand-painted tiles, 10 x 18. python3.13 ops/mock-headliners-night3-tiles.py <dir>"""
from PIL import Image, ImageDraw, ImageFilter; import sys, math, numpy as np
Q=208; rg=np.random.default_rng(2); SS=2; q=Q*SS
C=dict(b="#123E94",y="#F2A900",o="#D9541E",g="#1E7A5A",w="#F3EAD6",l="#5E8FCF")
def pat(k):
    im=Image.new("RGB",(q,q),C["w"]); d=ImageDraw.Draw(im); c=q/2
    P=lambda r,a:(c+r*q*math.cos(a),c+r*q*math.sin(a))
    def petal(r0,r1,w,a,col):
        pts=[]; 
        for t in np.linspace(0,1,24): pts.append((r0+(r1-r0)*t, w*math.sin(math.pi*t)**.9))
        f=[(c+q*(r*math.cos(a)-s*math.sin(a)),c+q*(r*math.sin(a)+s*math.cos(a))) for r,s in pts+[(r,-s) for r,s in pts[::-1]]]; d.polygon(f,fill=C[col])
    dot=lambda x,y,r,col:d.ellipse([x-r*q,y-r*q,x+r*q,y+r*q],fill=C[col])
    if k==0:
        for x in (0,q):
            for y in (0,q): dot(x,y,.36,"b"); dot(x,y,.29,"y"); dot(x,y,.2,"w"); dot(x,y,.13,"o")
        for i in range(8): petal(.05,.40 if i%2 else .30,.075,i*math.pi/4+(0 if 1 else 0),"b" if i%2==0 else "g")
        for i in range(4): petal(.08,.47,.085,i*math.pi/2,"b"); petal(.14,.40,.035,i*math.pi/2,"l")
        dot(c,c,.095,"y"); dot(c,c,.045,"o")
    if k==1:
        d.rectangle([0,0,q,q],fill=C["b"]); 
        for i in range(4): petal(0,.66,.16,math.pi/4+i*math.pi/2,"w"); petal(.1,.56,.085,math.pi/4+i*math.pi/2,"o")
        for i in range(4): petal(.08,.48,.07,i*math.pi/2,"y")
        dot(c,c,.1,"w"); dot(c,c,.055,"b")
    if k==2:
        d.rectangle([0,0,q,q],fill=C["y"]); d.ellipse([q*.07,q*.07,q*.93,q*.93],outline=C["b"],width=int(q*.035))
    if k==3: d.ellipse([q*.07,q*.07,q*.93,q*.93],outline=C["l"],width=int(q*.018))
    return im.resize((Q,Q),3)
# a brush never lays flat colour: thin the paint, wobble the edge
T=[pat(i) for i in range(4)]; W,H=10*Q,18*Q; im=Image.new("RGB",(W,H),C["w"])
for r in range(18):
    for c in range(10):
        edge=c in(0,9) or r in(0,3,9,15,17); k=None
        if edge: k=(r+c)%2
        elif r in(5,6,7,8,11,12,13,14) and c in(4,8): k=2 if r in(5,6,11,12) else 3
        if k is not None: im.paste(T[k].rotate(90*int(rg.integers(4))),(c*Q,r*Q))
a=np.asarray(im).astype(float); n=lambda s,m:np.asarray(Image.fromarray((rg.random((max(2,H//s),max(2,W//s)))*255).astype("uint8")).resize((W,H),3)).astype(float)/255*m-m/2
yy,xx=np.mgrid[:H,:W]; dx,dy=n(26,14)+n(70,14),n(26,14)+n(70,14); a=a[np.clip(yy+dy,0,H-1).astype(int),np.clip(xx+dx,0,W-1).astype(int)]
thin=(n(8,.16)+n(60,.26)+.13).clip(0,.4)[...,None]; w=np.array([243,234,214.]); a=a*(1-thin)+w*thin; a*=1+n(300,.09)[...,None]+np.repeat(np.repeat(rg.uniform(-.05,.03,(18,10)),Q,0),Q,1)[...,None]
Image.fromarray(a.clip(0,255).astype("uint8")).filter(ImageFilter.GaussianBlur(1)).save(sys.argv[1]+"/tilepaint.png")
