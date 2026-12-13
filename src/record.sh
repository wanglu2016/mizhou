#!/bin/bash
set -eo pipefail
# Build first, use the Blender-exported meshes and camera motion.
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-8}
mkdir -p shots
seqs=(0 144 264 384 504 648 792 912 1056 1224 1440)
for shot in "$@"; do
 lo=${seqs[$shot]};hi=${seqs[shot+1]}
 [ -s "shots/$shot.mp4" ] && continue
 echo "Take $shot: $lo .. $hi" >&2
 ./film 3840 3 "$lo" "$hi" | ffmpeg -hide_banner -nostdin -y -loglevel error -f rawvideo -pixel_format rgb24 -video_size 3840x2160 -framerate 24 -i - -an -filter_threads 2 -vf "scale=in_range=full:out_range=limited:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -profile:v high -level:v 5.1 -preset veryfast -threads 3 -crf 16 -maxrate 46M -bufsize 63M -g 96 -movflags +faststart "shots/$shot.part.mp4"
 mv "shots/$shot.part.mp4" "shots/$shot.mp4"
done
