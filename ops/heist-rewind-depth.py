import cv2,numpy as np,onnxruntime as ort,sys
S,A=sys.argv[1:3]; s=ort.InferenceSession(S+'/da.onnx'); n=s.get_inputs()[0].name
P={'l1h':'/tmp/claude-0/s/642284607970/scratchpad/g8/bs/l1-p_mptqpbkf_p7qv5.jpg','l4':'/tmp/claude-0/s/642284607970/scratchpad/g8/bs/l4-p_mptqpbkf_p7qv5.jpg','l7':'/tmp/claude-0/s/642284607970/scratchpad/g8/bs/l7-p_mptqpbkf_p7qv5.jpg','e8':'/tmp/claude-0/s/642284607970/scratchpad/g8/bs/ep08-champions.jpg','e8f':'/tmp/claude-0/s/642284607970/scratchpad/g8/bs/ep08-final.jpg'}
o=[]
for k,p in P.items():
    a=cv2.imread(p);h,w=a.shape[:2];f=728/max(h,w);q=cv2.resize(a,(round(w*f/14)*14,round(h*f/14)*14),interpolation=cv2.INTER_AREA)[...,::-1]/255.
    d=s.run(None,{n:((q-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)})[0].squeeze();d=(d-d.min())/(d.max()-d.min());d=cv2.resize(d.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);np.save(f'{S}/sw/{k}.npy',d);cv2.imwrite(f'{S}/sw/{k}.jpg',a);print(k,a.shape)
    o.append(np.hstack([cv2.resize(a,(300,480)),cv2.cvtColor(np.uint8(cv2.resize(d,(300,480)).clip(0,1)*255),8)]))
cv2.imwrite(S+'/l2/a.jpg',np.vstack([np.hstack(o[:3]),np.hstack(o[3:]+o[:1])]))
