#!/bin/bash
# Joins the picture and the two sound versions.
cd "$(dirname "$0")/.."
ffmpeg -v error -y -i work/picture3.mp4 -i audio/mix-v3.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart exports/one-minute-v3.mp4
ffmpeg -v error -y -i work/picture3.mp4 -i audio/effects-only-v3.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart exports/one-minute-v3-effects-only.mp4
