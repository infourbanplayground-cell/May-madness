import cv2,numpy as np,sys,glob
cv2.setNumThreads(1); S='/tmp/claude-0/s/642284607970/scratchpad/lon/'; c,ref=sys.argv[1],int(sys.argv[2]); n=len(glob.glob(f'{S}c{c}/*.jpg'))
rd=lambda i:cv2.imread(f'{S}c{c}/{i:04d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_2)
H={ref:np.eye(3)}; D=np.diag([2.,2.,1.])
for d in (1,-1):
    a=rd(ref); M=np.eye(3); i=ref
    while 1<=i+d<=n:
        i+=d; b=rd(i); p=cv2.goodFeaturesToTrack(a,500,.006,9); q,s,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(21,21),maxLevel=3); r,s2,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,winSize=(21,21),maxLevel=3); k=(s[:,0]>0)&(np.abs(r-p).max((1,2))<.6); y=p[k][:,0,1]; k2=np.where(k)[0][y<np.percentile(y,65)]
        h,_=cv2.findHomography(p[k2],q[k2],cv2.RANSAC,1.); M=h@M; H[i]=D@M@np.linalg.inv(D); a=b
np.save(f'{S}H{c}.npy',np.stack([H[i] for i in range(1,n+1)])); print(c,n,H[1][:2,2].round(),H[n][:2,2].round(),flush=True)
