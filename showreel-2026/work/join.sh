#!/bin/bash
# Joins the picture and the two sound versions.
cd "$(dirname "$0")/.."
ffmpeg -v error -y -i work/picture.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart exports/showreel-2026.mp4
ffmpeg -v error -y -i work/picture.mp4 -i audio/effects-only.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart exports/showreel-2026-effects-only.mp4
