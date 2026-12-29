#!/bin/bash
# sheet.sh out.jpg 1.2,3.4,...   stills side by side
cd "$(dirname "$0")/.."; d=work/st_$$; node ../.claude/skills/video-studio/kit/render.mjs ${F:-film/film.html} --stills "$2" --outdir $d --no-fit 2>&1 | grep -vE '\.jpg$|blank ok'
n=$(ls $d | wc -l | tr -d ' '); c=${3:-6}; r=$(( (n + c - 1) / c )); ffmpeg -v error -y -pattern_type glob -i "$d/*.jpg" -frames:v 1 -vf "scale=${4:-320}:-1,tile=${c}x${r}:padding=6:color=gray" "$1"; rm -r $d
