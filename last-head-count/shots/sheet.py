import cv2, sys, numpy as np, os
I = [cv2.resize(cv2.imread(f), (800, 450)) for f in sys.argv[2:]]
for i, f in zip(I, sys.argv[2:]): cv2.putText(i, os.path.basename(f)[:-4], (10, 30), 0, .8, (0, 255, 255), 2)
I += [I[0] * 0] * (len(I) % 2); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[k:k + 2]) for k in range(0, len(I), 2)]))
