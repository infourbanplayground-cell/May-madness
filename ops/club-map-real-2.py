import json,math,heapq,gzip
import numpy as np
M=json.load(open('map.json'));B=json.load(open('ms.json'))
R=[(k,t,g) for k,t,g in M['roads']]
d=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])
def chains(ws,turn=50):
    ws=[list(map(tuple,g)) for g in ws];out=[];used=[0]*len(ws)
    ends={}
    for i,g in enumerate(ws):
        for e in (0,1):ends.setdefault(g[-e],[]).append((i,e))
    for i in sorted(range(len(ws)),key=lambda i:-sum(d(a,b) for a,b in zip(ws[i],ws[i][1:]))):
        if used[i]:continue
        used[i]=1;c=ws[i][:]
        for flip in (0,1):
            if flip:c.reverse()
            while 1:
                a=math.atan2(c[-1][1]-c[-2][1],c[-1][0]-c[-2][0]);best=None
                for j,e in ends.get(c[-1],[]):
                    if used[j]:continue
                    g=ws[j] if e==0 else ws[j][::-1];b=math.atan2(g[1][1]-g[0][1],g[1][0]-g[0][0]);q=abs((b-a+math.pi)%math.tau-math.pi)
                    if q<math.radians(turn) and(best is None or q<best[0]):best=(q,j,g)
                if not best:break
                used[best[1]]=1;c+=best[2][1:]
        c.reverse();out.append(c)
    return out
L=lambda c:sum(d(a,b) for a,b in zip(c,c[1:]))
tr=chains([g for k,t,g in R if k=='trunk'],25);tr.sort(key=L,reverse=True)
for c in tr[:4]:print('trunk',round(L(c)),c[0],c[-1])
main=[]
for ks in(('primary',),('secondary',),('tertiary',),('residential',)):
    for c in chains([g for k,t,g in R if k in ks],40):
        if L(c)>(300 if ks[0]!='residential' else 380) and min(d(p,(0,100)) for p in c)<1100:main.append((ks[0],c))
print(len(main),[(k,round(L(c))) for k,c in main[:12]])
# routes
G={}
for k,t,g in R:
    v={'trunk':1.0,'trunk_link':1.1,'primary':1.1,'primary_link':1.2,'secondary':1.2,'tertiary':1.3}.get(k,1.7);one=t.get('oneway')=='yes'
    for a,b in zip(g,g[1:]):
        a,b=tuple(a),tuple(b);G.setdefault(a,[]).append((b,d(a,b)*v));G.setdefault(b,[]).append((a,d(a,b)*v*(8 if one else 1)))
_a=min((n for n in G if n[0]>150 and n[0]<185 and 15<n[1]<40),key=lambda n:d(n,(178,20)));_b=min((n for n in G if 180<n[0]<200 and -20<n[1]<18),key=lambda n:d(n,_a));print('link',_a,_b);G[_a].append((_b,d(_a,_b)));G[_b].append((_a,d(_a,_b)))
def near(p,ok=None):return min((n for n in G if ok is None or ok(n)),key=lambda n:d(n,p))
def path(s,e,free=()):
    q=[(0,s)];D={s:0};P={}
    while q:
        c,n=heapq.heappop(q)
        if n==e:break
        if c>D[n]:continue
        for m,w in G[n]:
            if c+w<D.get(m,1e9):D[m]=c+w;P[m]=n;heapq.heappush(q,(c+w,m))
    r=[e]
    while r[-1]!=s:r.append(P[r[-1]])
    return r[::-1]
PL=dict(ALMUNTASER=(120,400),QUSAI=(-384,-34),AAMIR=(190,-380),HASSAN=(200,-158))
gate=near((52,-52));print('gate',gate)
wb=[c for c in tr if L(c)>1500]
W={}
for n,p in PL.items():
    s=near(p) if n!='HASSAN' else None
    if n=='HASSAN':
        # the lane that runs west: nodes of trunk ways pointing -x
        T=[tuple(q) for k,t,g in R if k=='trunk' and g[-1][0]<g[0][0] for q in g];s=min(T,key=lambda q:d(q,p))
    if n=='HASSAN': s=min((q for q in G if -20<q[0]<60 and -140<q[1]<-112),key=lambda q:d(q,(20,-124)))
    r=path(s,gate);
    if n=='HASSAN': r=[(95,-163),(60,-158),(38,-140)]+r
    W[n]=[list(p)]+[list(q) for q in r];print(n,s,round(L(r)),len(r))
west=[c for c in wb if 1];
def orient(c,sgn):return c if (c[-1][0]-c[0][0])*sgn>0 else c[::-1]
# direction from the ways themselves
way={}
for k,t,g in R:
    if k=='trunk':
        for a,b in zip(g,g[1:]):way[(tuple(a),tuple(b))]=1
dirs=[]
for c in tr:
    f=sum((a,b) in way for a,b in zip(c,c[1:]));c=c if f>len(c)/2 else c[::-1];dirs.append(c)
wc=max((c for c in dirs if c[-1][0]<c[0][0]),key=L);ec=max((c for c in dirs if c[-1][0]>c[0][0]),key=L);print('west',L(wc),wc[0],wc[-1],'east',L(ec),ec[0],ec[-1])
co=[tuple(p) for t,g in M['land'] if t.get('natural')=='coastline' for p in g];co=sorted(set(co));print('coast mono',len(co))
keep=lambda g,r:min(d(p,(0,250)) for p in g)<r
bl=[g for h,g in B if keep(g,2300)]
mos=[g for t,g in M['build'] if t.get('building')=='mosque']
cen=lambda g:(sum(p[0] for p in g)/len(g),sum(p[1] for p in g)/len(g))
MC=[cen(g) for g in mos];n0=len(bl);bl=[g for g in bl if all(d(cen(g),c)>28 for c in MC)];print('buildings',n0,len(bl))
out=dict(credit="Roads and land: (c) OpenStreetMap contributors, ODbL. Building outlines: Microsoft Global ML Building Footprints, ODbL.",frame="metres in the club's own frame (ops/club3d.py): true north is 26.9 degrees clockwise of -y... see ops/club-map-prep",roads=[[k,1 if t.get('bridge') else 0,g] for k,t,g in R if keep(g,2500)],build=bl,land=[[t.get('natural') or t.get('landuse') or t.get('leisure') or t.get('amenity') or 'x',g] for t,g in M['land'] if t.get('natural')!='coastline' and keep(g,2300)],coast=co,west=wc,east=ec,main=main,way=W)
out['frame']="metres in the club's own frame (ops/club3d.py); true north points 26.9 degrees left of +y"
s=json.dumps(out,separators=(',',':'));gzip.open('m.json.gz','wt',compresslevel=9).write(s);import os;print(os.path.getsize('m.json.gz'))
import cv2
S=.7;x0,x1,y0,y1=-900,900,-900,1500;I=cv2.imread('b.png');I=np.full((int((y1-y0)*S),int((x1-x0)*S),3),(120,150,175),np.uint8);P=lambda g:np.int32([[(a-x0)*S,(y1-b)*S] for a,b in g])
for g in bl:cv2.fillPoly(I,[P(g)],(235,240,245))
for k,_,g in out['roads']:cv2.polylines(I,[P(g)],False,(60,60,60),2)
cv2.polylines(I,[P(wc)],False,(0,0,255),2);cv2.polylines(I,[P(ec)],False,(255,0,0),2)
for (n,g),c in zip(W.items(),((255,0,255),(0,200,255),(0,160,0),(0,0,120))):cv2.polylines(I,[P(g)],False,c,5);cv2.circle(I,P(g[:1])[0].tolist(),10,c,-1)
cv2.imwrite('w.png',I)
