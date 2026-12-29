#!/bin/zsh
# Renders every missing full-quality frame, two shots at a time, then joins the final film. Safe to run again after a stop.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p render/final render/knock
.venv/bin/python - <<'P'
import cv2, glob, os
for d in glob.glob('render/final/*') + ['render/knock']:
    for f in sorted(glob.glob(d + '/*.png'), key=os.path.getmtime)[-3:]:
        if cv2.imread(f) is None: os.remove(f); print('removed damaged', f)
P
say_(){ grep -E 'DONE|Error|error:|line [0-9]'; }
lane(){ for s in $@; do if [ $s = knock ]; then $B -b --factory-startup --python-exit-code 3 -P blender/knock.py -- render 1 360 2>&1 | say_; else $B -b --factory-startup --python-exit-code 3 -P blender/movie.py -- $s final 2>&1 | say_; fi; done; }
lane ${=LANE1:-s13 s02 s04 s10 s05} & lane ${=LANE2:-knock s11 s09 s14 s12 s01 s03 s08} & wait
[ -n "$NOJOIN" ] || .venv/bin/python shots/join_trailer.py final && ls -la render/*.mp4
