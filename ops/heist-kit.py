import sys;from PIL import Image,ImageDraw,ImageFont,ImageEnhance;import numpy as np
S=sys.argv[1];R=S+"/ppl/rb/repo/Assets/Avatars/Professions/Sports_Male_02/Textures/";K=2048/480
KIT=[("HAMED",149,"14806f","1c2033"),("QUSAI",153,"1b1a22","55575f"),("ALMUNTASER",161,"22306e","14141a"),("HASSAN",187,"c81f33","14141a"),("AAMIR",189,"f1ece2","1f2752"),("",0,"f1ece2","1f2752")]
h=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4))
b0=Image.open(R+"m301_body_color.tga").convert("RGB");print(b0.size);hd=Image.open(R+"m301_head_color.tga").convert("RGB")
def tone(im):
    a=np.asarray(im).astype(float)/255;l=a.mean(2,keepdims=True);sat=a.max(2,keepdims=True)-a.min(2,keepdims=True);w=np.clip((l-.30)/.15,0,1)*np.clip((sat-.10)/.10,0,1);t=a*np.array((.80,.66,.56));q=a*(1-w)+t*w;dk=np.clip((.42-l)/.15,0,1)*(1-w);q=q*(1-dk*.55);return Image.fromarray((q*255).clip(0,255).astype(np.uint8))
tone(hd).save(S+"/ppl/head.png");body=tone(b0)
for k,(n,p,c,s) in enumerate(KIT):
    im=body.copy();d=ImageDraw.Draw(im);r=lambda x0,y0,x1,y1,f:d.rectangle([x0*K,y0*K,x1*K,y1*K],fill=f);C,Z=h(c),h(s);dark=tuple(int(v*.72) for v in C)
    r(0,0,131,99,Z);r(343,0,474,99,Z);r(131,0,161,146,Z);r(319,0,349,146,Z)       # shorts
    r(126,146,353,297,C);r(157,28,323,410,C)                                       # shirt
    r(0,149,125,272,(236,234,228));r(355,149,480,272,(236,234,228))                # socks
    d.ellipse([(240-24)*K,(228-18)*K,(240+24)*K,(228+18)*K],fill=dark)
    ink=(24,23,28) if sum(C)>560 else (246,240,230)
    if n:
        t=Image.new("L",(int(150*K),int(120*K)));q=ImageDraw.Draw(t);f=lambda z:ImageFont.truetype(S+"/g8/w.ttf",z);z=int(21*K)
        while q.textlength(n,font=f(z))>92*K:z-=2
        q.text((75*K,20*K),n,font=f(z),fill=255,anchor="mm");q.text((75*K,72*K),str(p),font=f(int(56*K)),fill=255,anchor="mm");t=t.rotate(180);im.paste(Image.new("RGB",t.size,ink),(int(167*K),int(86*K)),t)
    im.save(S+f"/ppl/kit{k}.png")
    if k==4: im.resize((900,900)).save(S+"/l2/a.jpg")
