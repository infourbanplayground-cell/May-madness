"""Render -> look pictures: python3.13 ops/headliners-post-convert.py  (reads <scratch>/ps, writes looks-src/n1..n4)"""
from PIL import Image, ImageFilter; import numpy as np, os, sys
S='/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad/'; P=S+'ps/'; L='brand/headliners/looks-src/n'
NAME={'record':'label'}      # record.webp is the kiosk's own little record
def glow(im):               # the tubes are lit: their light spills, the core burns brighter
    a=np.asarray(im).astype(float)/255; h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]; px=x*416/w; py=y*740/h; R=np.where(py<206,np.hypot(px-208,(py-206)/.98),abs(px-208)); o=np.zeros_like(a)
    for r0,c,wd in ((193,(1,.36,.03),6.6),(174.5,(1,.05,.2),5)): m=np.clip((wd-abs(R-r0))/1.2,0,1)[...,None]; core=np.exp(-((R-r0)/2.6)**2)[...,None]; a=a*(1-m*.55)+m*.55*np.array(c)*1.05+core*m*np.array([.5,.46,.3]); o+=m*np.array(c)
    f=lambda s:np.asarray(Image.fromarray((o.clip(0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(s)),float)/255
    a=1-(1-a.clip(0,1))*(1-.6*f(16).clip(0,1))*(1-.55*f(60).clip(0,1)); return Image.fromarray((a.clip(0,1)*255).astype('uint8'))
W={1:'floor shirt shirtshade sheet vinyl',2:'jukebox record strip key keyon jpanel jpanel5 vinyl',3:'bbox ybox kbox close wall win winw winx speaker ledg ledy ledr ledoff keyr keyc keyk vinyl',4:'oudtop rugtop sleeve vinyl'}
for n,ks in W.items():
    os.makedirs(L+str(n),exist_ok=True)
    for k in ks.split():
        if not os.path.exists(P+k+'.png'): print('no render of',k); continue
        im=Image.open(P+k+'.png')
        if n==3 and k!='vinyl': q=np.asarray(im.convert('RGBA')).astype(float).copy(); g=(q[...,:3]@[.3,.59,.11])[...,None]; q[...,:3]=(g+(q[...,:3]-g)*1.25).clip(0,255); im=Image.fromarray(q.astype('uint8'))      # enamel and lamps get back what the film curve took
        if k in 'floor shirt jukebox record bbox ybox kbox close wall oudtop rugtop'.split(): (glow(im.convert('RGB')) if k=='jukebox' else im.convert('RGB')).save(L+f'{n}/{NAME.get(k,k)}.webp',quality=86,method=6)
        elif k=='shirtshade':                       # white cloth: only the light and the folds are left, to lie over the print
            a=np.asarray(im.convert('L')).astype(float); a=np.clip(a/np.percentile(a[500:1600,250:830],70),0,1); Image.fromarray((a*255).astype('uint8')).convert('RGB').save(L+f'{n}/{k}.webp',quality=84,method=6)
        else:                                       # the shadow catcher's faint veil goes, and nothing stops at the picture's edge
            a=np.asarray(im.convert('RGBA')).astype(float).copy(); h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]; e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y)); al=a[...,3]/255; al=np.clip((al-.16)/.84,0,1)*np.clip(e/(5 if w<400 else 8),0,1); al=al*np.clip((53.6*w/120-np.hypot(x-w*.5,y-h*58/120))/3+.5,0,1) if k=='speaker' else al; a[...,3]=al*255; a[...,:3]*={'sheet':1.17,'sleeve':1.16,'strip':1.12}.get(k,1); a=a.clip(0,255); Image.fromarray(a.astype('uint8')).save(L+f'{n}/{k}.webp',quality=88,method=6)
    g=Image.open(P+'grain.png'); g.save(L+f'{n}/grain.webp',quality=70,method=6)
Image.open(S+'wall/curtain.png').convert('RGB').resize((832,1480),3).save(L+'2/curtain.webp',quality=84,method=6)
