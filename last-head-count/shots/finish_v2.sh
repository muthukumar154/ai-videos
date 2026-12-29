#!/bin/zsh
# Renders what is missing, joins the film, checks it, and opens it only if the checks pass. Safe to run again after a stop.
cd "${0:A:h}/.."; LOCK=render/.finish.pid
[ -f $LOCK ] && kill -0 $(cat $LOCK) 2>/dev/null && { echo "already running"; exit 0; }
echo $$ > $LOCK; trap 'rm -f $LOCK' EXIT; echo "START $(date)"
V=render/THE-LAST-HEAD-COUNT.mp4; OUT=render/THE-LAST-HEAD-COUNT-v2.mp4
for try in 1 2; do ./shots/final_cut.sh; [ -f $V ] && break; echo "retry"; done
[ -f $V ] || { echo "FAILED: the film was not joined $(date)"; exit 1; }
R=$(./shots/check_film.sh $V render/v2-sheet.png 2>&1); echo "$R"
if echo "$R" | grep -q 'h264,1920,1080,24/1,88' && echo "$R" | grep -q 'frames 2112 cuts'; then mv $V $OUT; open $OUT; echo "READY $(date)"; else echo "CHECK FAILED $(date)"; exit 1; fi
