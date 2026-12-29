#!/bin/zsh
# add_credits.sh film.mp4 sound.wav out.mp4 : adds render/credits after the film. The film's picture is copied, not compressed again.
cd "${0:A:h}/.."; T=$(mktemp -d); print -l "file '${1:A}'" "file '${PWD}/render/credits/credits.mp4'" > $T/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -i $2 -i render/credits/tail.wav -filter_complex "[1:a]aresample=48000,aformat=channel_layouts=stereo[a];[2:a]aresample=48000,aformat=channel_layouts=stereo[b];[a][b]concat=n=2:v=0:a=1[s]" -map 0:v -map "[s]" -c:v copy -c:a aac -b:a 256k -movflags +faststart $3
