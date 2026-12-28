"""Run in the work folder (smp/nights.json = SaveMyPlay clips per night): a wide court clip -> vertical frames that follow the player nearest the camera."""
import cv2,numpy as np,json,subprocess,os,sys
from multiprocessing import Pool
cv2.setNumThreads(1)
o=json.load(open('smp/nights.json'));C={c['id']:c for v in o.values() for c in v}
S=[(2509322,5.9,1.0,1.3),(2409089,2.2,1.0,1.2),(2434048,.9,.9,1.4),(2441410,3.5,1.0,1.3),(2500042,1.5,1.0,1.2),(2409112,6.7,1.0,1.4),(2466627,1.6,1.0,1.3),(2432979,3.7,1.0,1.3),(2441315,3.5,1.0,1.4),(2409592,1.4,1.0,1.3),(2409081,.9,.8,1.4),(2476057,4.4,1.0,1.3)]
def f(a):
  i,pk,be,af=a;c=C[i];st=max(0,c['duration']-9)+pk-be;d=be+af;W,H=1920,1080
  raw=subprocess.run(['timeout','80','ffmpeg','-v','error','-ss',f'{st:.2f}','-i',c['video'],'-t',f'{d:.2f}','-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
  F=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3);n=len(F)
  G=[cv2.GaussianBlur(cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(480,270)),(5,5),0).astype(np.float32) for x in F]
  med=np.median(np.stack(G[::3]),0);xs=[];ws=[]
  for g in G:
    m=(np.abs(g-med)>24).astype(np.uint8);m[:75]=0;m=cv2.dilate(m,np.ones((9,5)));k,l,s,ce=cv2.connectedComponentsWithStats(m)
    if k<2: xs.append(np.nan);ws.append(0);continue
    sc=[s[j,4]*(ce[j][1]/270)**2 for j in range(1,k)];j=1+int(np.argmax(sc));xs.append(ce[j][0]*4);ws.append(sc[j-1])
  xs=np.array(xs);pi=int(np.nanargmax(ws));t=np.arange(n);ok=~np.isnan(xs)
  # stay with the peak player: drop jumps
  keep=np.zeros(n,bool);keep[pi]=1
  for r in(range(pi+1,n),range(pi-1,-1,-1)):
    last,lj=xs[pi],pi
    for j in r:
      if ok[j] and abs(xs[j]-last)<60+45*abs(j-lj): keep[j]=1;last,lj=xs[j],j
  x=np.interp(t,t[keep],xs[keep]);kx=np.exp(-.5*(np.arange(-24,25)/9)**2);kx/=kx.sum();x=np.convolve(np.pad(x,24,'edge'),kx,'valid')
  ch=980;cw=ch*9/16;x=np.clip(x,cw/2,W-cw/2);os.makedirs(f'foot/{i}',exist_ok=True)
  for j in range(n):
    M=np.float32([[1920/ch,0,540-x[j]*1920/ch],[0,1920/ch,1920-1080*1920/ch]]);q=cv2.warpAffine(F[j],M,(1080,1920),flags=cv2.INTER_CUBIC);cv2.imwrite(f'foot/{i}/{j:03d}.jpg',q,[1,94])
  return i,n,pi
with Pool(4) as P: print(P.map(f,S,chunksize=1))
rows=[]
for a in S:
  n=len(os.listdir(f'foot/{a[0]}'));rows.append(np.hstack([cv2.resize(cv2.imread(f'foot/{a[0]}/{int(k*(n-1)/5):03d}.jpg'),(158,281)) for k in range(6)]));cv2.putText(rows[-1],str(a[0]),(4,20),0,.6,(0,255,255),2)
cv2.imwrite('fin/cut.jpg',np.vstack([np.hstack(rows[k:k+2]) for k in range(0,12,2)]))
