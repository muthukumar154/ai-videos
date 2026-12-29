"""check_motion.py out.png folder...  : damaged frames, sudden jumps, and six pictures from each shot"""
import cv2, sys, glob, os, numpy as np
R = []
for d in sys.argv[2:]:
    F = sorted(glob.glob(d + '/*.png')); I = [cv2.imread(f) for f in F]; bad = [os.path.basename(f) for f, i in zip(F, I) if i is None]
    if bad: print(d, 'DAMAGED', bad); continue
    s = [cv2.resize(i, (320, 180), interpolation=cv2.INTER_AREA).astype(np.float32) for i in I]; D = np.array([abs(a - b).mean() for a, b in zip(s, s[1:])]); k = D.argsort()[::-1][:3]
    print(d, len(F), 'usual change', round(float(np.median(D)), 2), 'largest', [(round(float(D[q]), 2), os.path.basename(F[q + 1])[:-4]) for q in k]); R.append(np.hstack([cv2.resize(I[int(q)], (480, 270)) for q in np.linspace(0, len(F) - 1, 6)]))
cv2.imwrite(sys.argv[1], np.vstack(R))
