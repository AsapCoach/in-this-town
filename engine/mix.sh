#!/bin/bash
# bash engine/mix.sh episodes/epNNN   -> videos/epNNN.mp4   (scenes + voice + bed, voice always on top)
# 2026-12-22: whispered lines were buried under the effects; the voice is now levelled (whispers stay softer, but audible) and the bed ducks harder.
set -e; EP=$(realpath "$1"); N=$(basename "$EP"); ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$EP/out"; mkdir -p "$ROOT/videos"
ls scenes/s*.mp4 | sed "s/^/file '/; s/$/'/" > list.txt; ffmpeg -y -v error -f concat -safe 0 -i list.txt -c copy video.mp4
T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
ffmpeg -y -v error -i video.mp4 -i voice.wav -i bed.wav -filter_complex "[1:a]aresample=44100,acompressor=threshold=-34dB:ratio=4:attack=4:release=150:makeup=12dB,alimiter=limit=0.9,pan=stereo|c0=c0|c1=c0,apad=whole_dur=$T,asplit=2[v1][v2];[2:a]volume=0.55[b];[b][v1]sidechaincompress=threshold=0.025:ratio=7:attack=8:release=250[d];[d][v2]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.0:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$ROOT/videos/$N.mp4"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$ROOT/videos/$N.mp4"
