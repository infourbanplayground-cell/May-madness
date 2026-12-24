# the nine screens: corners read by eye on frame 1, carried through the clip by image registration
import cv2,numpy as np,sys,glob
W=sys.argv[1]; fs=sorted(glob.glob(W+'/k/room/*.jpg'))
q0=2.*np.array([[(108,102),(241,96),(243,211),(112,214)],[(260,95),(388,80),(391,198),(264,206)],[(408,72),(544,55),(545,187),(412,193)],[(110,235),(243,233),(244,346),(113,348)],[(264,231),(391,224),(393,342),(267,346)],[(411,225),(544,217),(546,338),(415,341)],[(114,376),(244,374),(246,479),(117,480)],[(265,375),(393,373),(395,484),(268,481)],[(412,374),(546,372),(548,490),(415,487)]])
g=lambda f:cv2.GaussianBlur(cv2.resize(cv2.imread(f)[:960,:,1],None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA),(0,0),1).astype(np.float32)
A=g(fs[0]); H=np.eye(3,dtype=np.float32); Hs=[]; cc=[]
for f in fs: c,H=cv2.findTransformECC(A,g(f),H,cv2.MOTION_HOMOGRAPHY,(3,60,1e-5),None,3); Hs.append(H/H[2,2]); cc.append(c)
K=np.diag([.4,.4,1.]); Hs=np.array([np.linalg.inv(K)@h@K for h in Hs]); Hs=(Hs/Hs[:,2:,2:]).reshape(-1,9); t=np.linspace(-1,1,len(Hs)); sm=np.stack([np.polyval(np.polyfit(t,Hs[:,i],6),t) for i in range(9)],1)
f=lambda X:np.array([[cv2.perspectiveTransform(q[None],h.reshape(3,3))[0] for q in q0] for h in X]); P=f(sm); print('match',round(float(min(cc)),3),'smoothing moved corners at most',abs(P-f(Hs)).max().round(1),'px'); np.save(W+'/k/screens.npy',P); o=[]
for n in (0,60,118):
    im=cv2.imread(fs[n]); [cv2.polylines(im,[q.astype(int)],True,(0,255,0),2) for q in P[n]]; o.append(cv2.resize(im[:1150],(560,575)))
cv2.imwrite(W+'/scr.jpg',np.hstack(o))
