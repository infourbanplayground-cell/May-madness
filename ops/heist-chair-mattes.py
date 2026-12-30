"""THE CHAIR: a soft cut-out (ISNet, local) of whoever is in each frame, so the camera can fly past them.  python3 ops/heist-chair-mattes.py <isnet.onnx> <clips> <out>  (PART=i/n)"""
import os, sys, cv2, numpy as np, onnxruntime as ort
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; ART = R + "brand/heist/nights/ep09/vault-part-2/art/"; NET, CL, OUT = sys.argv[1:4]
J = [(f"{CL}/{c}/{k:04d}.png", f"{c}-{k:04d}") for c, a, b in (("1", 119, 120), ("2", 30, 112), ("3", 46, 120), ("4", 42, 120), ("5", 10, 92)) for k in range(a, b + 1)] + [(ART + n + ".jpg", n) for n in ("03-hamed", "04-qusai", "05-almuntaser", "06-hassan", "08-vault-man")]
i, n = map(int, os.environ.get("PART", "0/1").split("/")); o = ort.SessionOptions(); o.intra_op_num_threads = 1; s = ort.InferenceSession(NET, o); nm = s.get_inputs()[0].name; os.makedirs(OUT, exist_ok=True)
for p, k in J[i::n]:
    if os.path.exists(f"{OUT}/{k}.png"): continue
    a = cv2.imread(p); x = cv2.resize(a, (1024, 1024))[..., ::-1].astype(np.float32) / 255 - .5; m = s.run(None, {nm: x.transpose(2, 0, 1)[None]})[0].squeeze(); m = (m - m.min()) / (m.max() - m.min()); cv2.imwrite(f"{OUT}/{k}.png", (cv2.resize(m, (540, 960)) * 255).astype(np.uint8))
