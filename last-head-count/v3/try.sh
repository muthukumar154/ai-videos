#!/bin/zsh
# try.sh sXX:frame,frame [sXX:...]   small quick stills -> v3/looks/sXX-FFF.png      (FULL=1 for 1920x1080)
# try.sh sXX preview                 every second frame, small -> render/preview-v3/sXX/
# try.sh knock 6b 7a 7b 7c           stills of the gate scene -> v3/looks/
# Only one test runs at a time on this Mac: others wait here for their turn.
cd "${0:A:h}/.."; L=v3/.lock; until mkdir $L 2>/dev/null; do [ -f $L/pid ] && ! kill -0 $(cat $L/pid) 2>/dev/null && rm -rf $L; sleep 2; done; echo $$ > $L/pid; trap 'rm -rf $L' EXIT INT TERM
B=/Applications/Blender.app/Contents/MacOS/Blender; say_() { grep -vE '^(Blender [0-9]|Fra:|Saved:|Time:|$|[0-9:.]+ +(render|fbx|glTF|gltf)|INFO|.*Importing|.*Import finished|Blender quit|Info:)' | tail -40 }
if [ "$1" = knock ]; then shift; $B -b --factory-startup --python-exit-code 3 -P v3/knock.py -- still $@ 2>&1 | say_
elif [ "$2" = preview ]; then rm -rf render/preview-v3/$1; $B -b --factory-startup --python-exit-code 3 -P v3/movie.py -- $1 preview 2>&1 | say_
else for x in $@; do $B -b --factory-startup --python-exit-code 3 -P v3/movie.py -- ${x%%:*} still ${(s:,:)${x#*:}} 2>&1 | say_; done; fi
