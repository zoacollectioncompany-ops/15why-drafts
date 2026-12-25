#!/bin/bash
# run inside an episode folder after the stills look right: full render + audio + mux -> OUT.mp4
set -e; H=$(cd "$(dirname "$0")"; pwd); OUT=${1:-out.mp4}
N=$(python3 -c "import json;print(int(json.load(open('vo/timing.json'))['dur']*30))"); Q=$(( (N+3)/4 )); rm -f p?.mp4 list.txt
for i in 0 1 2 3; do A=$((i*Q)); B=$(( (i+1)*Q<N ? (i+1)*Q : N )); node "$H/rend.js" $A $B p$i.mp4 & echo "file p$i.mp4" >> list.txt; done; wait
python3 "$H/audio.py"
ffmpeg -y -v error -f concat -i list.txt -i mix.wav -map 0:v -map 1:a -c:v copy -af "acompressor=threshold=-22dB:ratio=3:attack=4:release=120:makeup=1,volume=15dB,aresample=192000,alimiter=limit=0.76:attack=2:release=60:level=0,aresample=48000" -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
rm -f p?.mp4 list.txt
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -vf freezedetect=n=-60dB:d=1 -f null - 2>&1 | sed -n '/freeze_/p;/Summary:/,$p' | grep -E "freeze_|I:|Peak:|LRA:"
