"""pics.py out.png name...  : puts stills from shots/looks together, a little brighter"""
import cv2, sys, numpy as np
I = []
for n in sys.argv[2:]: i = cv2.convertScaleAbs(cv2.resize(cv2.imread(f'shots/looks/{n}.png'), (800, 450)), alpha=1.5); cv2.putText(i, n, (8, 30), 0, .9, (0, 255, 255), 2); I.append(i)
I += [I[0] * 0] * (-len(I) % 3); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[k:k + 3]) for k in range(0, len(I), 3)]))
