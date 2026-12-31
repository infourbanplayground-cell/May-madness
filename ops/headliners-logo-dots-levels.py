import subprocess,numpy as np,json,sys
S=sys.argv[1]; T0=30.0-.0
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(T0),'-t','6.2','-i',S+'/m.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32)
B=[(40,130),(130,700),(700,3500),(3500,14000)]; n=2048; L=[]
for f in range(180):
    i=int(f/30*44100); w=a[i:i+n]; w=np.pad(w,(0,n-len(w)))*np.hanning(n); X=np.abs(np.fft.rfft(w))**2; q=np.fft.rfftfreq(n,1/44100); L.append([10*np.log10(X[(q>=l)&(q<h)].mean()+1e-9) for l,h in B])
L=np.array(L); lo,hi=np.percentile(L,20,0),np.percentile(L,96,0); L=np.clip((L-lo)/(hi-lo),0,1); o=[]; c=np.zeros(4)
for v in L: c=np.maximum(v,c-.12); o.append([float(x) for x in np.clip(.2+.8*c**1.7,.2,1)])
for f in range(156,180): o[f]=0
json.dump(o,open(S+'/lv.json','w'))
