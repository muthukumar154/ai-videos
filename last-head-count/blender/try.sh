#!/bin/zsh
# try.sh s05:140 ...  stills from movie_edit.py, two at a time
cd "${0:A:h}/.."; one() { /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 3 -P blender/movie_edit.py -- ${1%%:*} ${KIND:-still} ${(s:,:)1#*:} 2>&1 | grep -E 'SECONDS|BED|LAP|PINCH|head at|Error|error:|\.py", line' }
for a b in $@; do one $a & [ -n "$b" ] && one $b & wait; done
