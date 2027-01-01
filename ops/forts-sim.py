import random,math,sys
from multiprocessing import Pool
VAL=[3]*4+[1]*14
NM=['Muscat','Sohar','Sur','Salalah']
win=lambda a,b: random.random()<1/(1+math.exp(-(a-b)))
def night(sk,house,G,miss=None):
    pl=[]
    for h in range(G):
        m=[p for p in sk if house[p]==h]; pl+=random.sample(m,min(32//G,len(m)))
    # short houses: guests play for them
    side={p:house[p] for p in pl}; spare=[p for p in sk if p not in side]
    for h in range(G):
        while sum(v==h for v in side.values())<32//G:
            g=spare.pop(random.randrange(len(spare))); side[g]=h; pl.append(g)
    random.shuffle(pl); pr=[(pl[i],pl[i+1]) for i in range(0,32,2)]
    s=[(sk[a]+sk[b])*.7 for a,b in pr]; w=[0]*16
    for r in range(3):
        o=list(range(16)); random.shuffle(o); o.sort(key=lambda i:-w[i])
        for i in range(0,16,2):
            a,b=o[i],o[i+1]; w[a if win(s[a],s[b]) else b]+=1
    q=[i for i in range(16) if w[i]>1]; random.shuffle(q)
    while len(q)>1:
        q=[(q[i] if win(s[q[i]],s[q[i+1]]) else q[i+1]) for i in range(0,len(q),2)]
        for x in q: w[x]+=1
    H=[0]*G; P={}
    for (a,b),x in zip(pr,w):
        for p in (a,b): H[side[p]]+=x; P[p]=x
    assert sum(H)==62
    return H,P
def sc(own,G): return [sum(v for o,v in zip(own,VAL) if o==h) for h in range(G)]
def take(own,w,G,m,red,pol,log=None):
    own=own[:]; used=not red
    for big,k in ((1,m),(0,2*m)):
        for _ in range(k):
            s=sc(own,G); c=[i for i in range(18) if (VAL[i]>1)==big and own[i]!=w]
            if log is not None: c=[i for i in c if i not in log['t']]
            if not c: continue
            e=[i for i in c if own[i]<0]
            i=random.choice(e) if e else (max(c,key=lambda i:(s[own[i]],random.random())) if pol=='leader' else random.choice(c))
            if log is not None: log['t'].add(i)
            if big and own[i]>=0 and not used:
                used=True
                if random.random()<.5:
                    if log is not None: log['x'].append(('saved',i,own[i]))
                    continue
            if log is not None: log['x'].append(('took',i,own[i]))
            own[i]=w
    return own
def setup(G,n=56):
    sk={p:random.gauss(0,1) for p in range(n)}; o=sorted(sk,key=lambda p:-sk[p]); house={}
    for i in range(0,n,G):
        hs=list(range(G)); 
        if (i//G)%2: hs.reverse()
        for p,h in zip(o[i:i+G],hs): house[p]=h
    return sk,house
def run(a):
    seed,G,red,pol,chg,N=a; random.seed(seed); mid=al=op=ft=nt=best=hurt=zero=0
    for _ in range(N):
        sk,house=setup(G); own=[-1]*18; wins=[0]*G
        for n in range(9):
            if n==4 and chg=='third':     # a third of every squad leaves, newcomers of random level arrive
                for p in random.sample(list(sk),18): sk[p]=random.gauss(0,1)
            if n==4 and chg=='best':      # house 0 loses its two best, replaced by average
                for p in sorted((p for p in sk if house[p]==0),key=lambda p:-sk[p])[:2]: sk[p]=0
            if n==4 and chg=='short':     # house 0 loses 9 of its squad
                for p in [p for p in sk if house[p]==0][:9]: del sk[p]; del house[p]
            H,_P=night(sk,house,G); t=max(H); nt+=H.count(t)>1
            w=random.choice([h for h in range(G) if H[h]==t]); m=2 if n==8 else 1; wins[w]+=1
            if n==8:
                f=lambda h:(lambda t:t[h]==max(t))(sc(take(own,h,G,m,False,pol),G)); s=sc(own,G)
                al+=f(s.index(min(s))); op+=sum(map(f,range(G)))
            own=take(own,w,G,m,red,pol)
            if n==4: s=sc(own,G); l=s.index(max(s))
        s=sc(own,G); W=s.index(max(s)); mid+=W==l; ft+=s.count(max(s))>1; best+=wins[W]==max(wins); hurt+=W==0; zero+=wins.count(0)/G
    return [x/N for x in (mid,al,op,ft,nt/9,best,hurt,zero)]
if __name__=='__main__':
    jobs=[(G,r,p,c) for G,r,p,c in ((4,0,'leader',''),(4,1,'leader',''),(4,1,'rand',''),(8,1,'leader',''),(8,1,'rand',''),(4,1,'leader','third'),(4,1,'leader','best'),(4,1,'leader','short'))]
    with Pool(4) as P: R=P.map(run,[(i,*j,2500) for i,j in enumerate(jobs)])
    for j,r in zip(jobs,R): print(j,dict(zip('mid lastalive open finaltie nighttie mostnightswins house0 share_never_won'.split(),[round(x,2) for x in r])))
    random.seed(2027); sk,house=setup(4); N=['Nizwa','Bahla','Jabrin','Nakhal']; own=[-1]*18; T={}
    for n in range(9):
        H,Pp=night(sk,house,4); 
        for p,x in Pp.items(): T[p]=T.get(p,0)+x
        t=max(H); c=[h for h in range(4) if H[h]==t]; w=random.choice(c); log={'t':set(),'x':[]}
        own=take(own,w,4,2 if n==8 else 1,1,'leader',log)
        print(n+1,dict(zip(N,H)),'tie' if len(c)>1 else '','->',N[w],[(k,NM[i] if i<4 else 'small','from '+N[o] if o>=0 else 'empty') for k,i,o in log['x']],'MAP',dict(zip(N,sc(own,4))))
    print('top players',sorted(T.values(),reverse=True)[:6],'players',len(T))
