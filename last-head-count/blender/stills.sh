#!/bin/zsh
# stills.sh s01:80 s02:40,90 ... renders stills, two shots at a time
cd "${0:A:h}/.."; one() { /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 3 -P blender/movie.py -- ${1%%:*} still ${(s:,:)1#*:} 2>&1 | grep -E 'SECONDS|Error|error:|movie.py", line|film.py", line' }
for a b in $@; do one $a & [ -n "$b" ] && one $b & wait; done
