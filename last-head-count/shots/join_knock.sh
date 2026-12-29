#!/bin/zsh
# Joins the knock frames, sound and subtitle pictures into shots/knock-test.mp4. Usage: join_knock.sh <folder with 1.png and 2.png>
set -e; cd "${0:A:h}/.."
n=$(ls render/knock | wc -l | tr -d ' '); [ $n = 360 ] || { echo "only $n of 360 frames"; exit 1; }
ffmpeg -v error -y -framerate 24 -i render/knock/%04d.png -loop 1 -framerate 24 -t 15 -i $1/1.png -loop 1 -framerate 24 -t 15 -i $1/2.png -i audio/knock.wav -filter_complex "[0]noise=alls=5:allf=t[v];[1]format=rgba,fade=in:st=6.65:d=0.15:alpha=1,fade=out:st=9.15:d=0.15:alpha=1[a];[2]format=rgba,fade=in:st=9.5:d=0.15:alpha=1,fade=out:st=11.35:d=0.15:alpha=1[b];[v][a]overlay=enable='between(t,6.65,9.3)'[x];[x][b]overlay=enable='between(t,9.5,11.5)',fade=in:0:8,format=yuv420p[o]" -map "[o]" -map 3:a -c:v libx264 -crf 16 -preset medium -c:a aac -b:a 256k -t 15 -movflags +faststart shots/knock-test.mp4
