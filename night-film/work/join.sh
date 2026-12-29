#!/bin/bash
# bash work/join.sh NAME : joins work/picture.mp4 with audio/mix.wav and effects-only.wav. Never overwrites a film.
cd "$(dirname "$0")/.."; mkdir -p exports; for k in "mix:" "effects-only:-effects-only"; do o="exports/$1${k#*:}.mp4"; [ -e "$o" ] && { echo "$o exists, choose a new name"; exit 1; }; ffmpeg -v error -n -i work/picture.mp4 -i "audio/${k%%:*}.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$o" && echo "$o"; done
