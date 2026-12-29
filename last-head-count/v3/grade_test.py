import subprocess, sys, os, numpy as np, cv2; sys.path.insert(0, 'v3'); import grade
R = []
for spec in sys.argv[2:]:
    q_ = spec.split('@'); p = q_[0]; sh = q_[1] if len(q_) > 1 else '0'; g = q_[2] if len(q_) > 2 else '1.14'; cv2.imwrite('/private/tmp/claude-501/s/573866158777/scratchpad/gi.png', cv2.resize(cv2.imread(p), (1920, 1080))); subprocess.run(['nice', '-n', '10', 'ffmpeg', '-v', 'error', '-y', '-i', '/private/tmp/claude-501/s/573866158777/scratchpad/gi.png', '-filter_complex', grade.filters('0:v', 'out', int(sh), gain=float(g)), '-map', '[out]', '-frames:v', '1', '/private/tmp/claude-501/s/573866158777/scratchpad/gt.png'], check=True)
    f = lambda q: cv2.resize(cv2.imread(q), (960, 540), interpolation=cv2.INTER_AREA); R.append(np.hstack([f(p), f('/private/tmp/claude-501/s/573866158777/scratchpad/gt.png')]))
cv2.imwrite(sys.argv[1], np.vstack(R))
