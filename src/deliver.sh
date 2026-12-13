#!/bin/bash
set -euo pipefail
for i in {0..9}; do printf "file 'shots/%s.mp4'\n" "$i"; done > edits.txt
ffmpeg -v error -y -f concat -safe 0 -i edits.txt -i Mizhou.wav -map 0:v -map 1:a -vf "ass=poem.ass,fade=in:n=14,fade=out:s=1420:n=20" -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -crf 16 -preset veryfast -threads 7 -g 72 -maxrate 56M -bufsize 96M -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -metadata title="江城子·密州出猎" -movflags +faststart Mizhou-4K.mp4
ffmpeg -v error -y -i Mizhou-4K.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset fast -crf 21 -maxrate 2780k -bufsize 5400k -g 48 -c:a aac -b:a 160k -movflags +faststart Mizhou-web.mp4
