#!/bin/zsh
# Waits for all 14 parts, joins version 3, checks it, and opens it. Waits up to 20 minutes for the final verify agent (v3/VERIFIED), stops if v3/HOLD exists.
cd "${0:A:h}/.."; need=(s01:168 s02:96 s03:120 s04:96 s05:144 s08:120 s09:72 s10:192 s11:120 s12:144 s13:168 s14:120)
ready() { setopt localoptions nullglob; for x in $need; do f=(render/final-v3/${x%%:*}/*.png); [ ${#f} -eq ${x##*:} ] || return 1; done; f=(render/knock-v3/*.png); [ ${#f} -eq 360 ] || return 1; r=(v3/queue/*.run v3/queue/*.todo); [ ${#r} -eq 0 ] }
until ready; do sleep 15; done; echo "ALL PICTURES $(date)"; P=render/THE-LAST-HEAD-COUNT-v3.part.mp4; O=render/THE-LAST-HEAD-COUNT-v3.mp4
.venv/bin/python shots/join_v3.py final && R=$(./shots/check_film.sh $P render/v3-sheet.png 2>&1); echo "$R"
echo "$R" | grep -q 'h264,1920,1080,24/1,88' && echo "$R" | grep -q 'frames 2112 cuts' || { echo "FAILED $(date)"; exit 1; }
C=render/THE-LAST-HEAD-COUNT-v3.credits.mp4; ./shots/add_credits.sh $P audio/trailer.wav $C; K=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames,width,height -of csv=p=0 $C); echo "with credits $K"
[ "$K" = "1920,1080,2472" ] || { echo "FAILED credits $(date)"; exit 1; }
mv $C $O; rm -f $P; echo "JOINED $(date)"
for i in {1..80}; do [ -f v3/VERIFIED ] && break; [ -f v3/HOLD ] && { echo "HELD $(date)"; exit 0; }; sleep 15; done; open $O; echo "OPENED $(date)"
