"""Lamps spill, colours come back after the film curve. python3.13 ops/mock-headliners-night3-grade.py <dir> [names]"""
from PIL import Image, ImageFilter; import numpy as np, sys
D=sys.argv[1]
for k in sys.argv[2:] or ("boombox","marquee","tiles"):
    im=Image.open(f"{D}/{k}.png").convert("RGB").resize((1080,1921 if k=="x" else 1920),3); a=np.asarray(im).astype(float)/255; g=a@[.3,.59,.11]; a=(g[...,None]+(a-g[...,None])*{"boombox":1.25,"marquee":1.3,"tiles":1.32}[k]).clip(0,1)
    if k!="tiles":
        hot=np.clip((g-(.72 if k=="marquee" else .8))/.2,0,1)[...,None]*a
        if k=="boombox": hot[:200]*=0; hot[360:]*=0
        f=lambda s:np.asarray(Image.fromarray((hot*255).astype("uint8")).filter(ImageFilter.GaussianBlur(s))).astype(float)/255
        c=np.array([1,.62,.28]) if k=="marquee" else np.array([1,.6,.25]); a=1-(1-a)*(1-.45*f(14)*c)*(1-.6*f(60)*c)
    Image.fromarray((a.clip(0,1)*255).astype("uint8")).save(f"{D}/{k}-g.jpg",quality=95)
