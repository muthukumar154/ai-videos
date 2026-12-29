#!/bin/zsh
# Finishes whatever frames are missing, then joins the rough cut. Safe to run again after a stop.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender
knock(){ $B -b --factory-startup --python-exit-code 3 -P blender/knock.py -- render 1 360 2>&1 | grep -E 'DONE|Error|error:|line [0-9]'; }
prev(){ for s in s09 s10 s04; do $B -b --factory-startup --python-exit-code 3 -P blender/movie.py -- $s preview 2>&1 | grep -E 'DONE|Error|error:|line [0-9]'; done; }
knock & prev & wait
echo "knock $(ls render/knock | wc -l)"; .venv/bin/python shots/join_trailer.py preview && ls -la shots/rough-cut.mp4
