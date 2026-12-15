#!/bin/bash
# Final composite: graded bg + typewriter overlay + film grain, voice + score + foley mixed to -14 LUFS.
set -e
B=$1; OV=$2; VOICE=$3; OUT=$4; DUR=$5
ffmpeg -v error -y -i $B/bg.mp4 -framerate 30 -i $OV/%04d.png -i "$VOICE" -i $B/music.wav -i $B/sfx.wav -filter_complex "
[0:v][1:v]overlay=format=auto,noise=alls=7:allf=t,format=yuv420p[v];
[2:a]aresample=48000,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,equalizer=f=3000:t=q:w=1:g=2,adelay=0|0,apad=pad_dur=0.3,asplit[vo][sc];
[3:a]volume=0.32[mu];
[mu][sc]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=350[mud];
[4:a]volume=${SFXV:-0.11}[fx];
[vo][mud][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
 -map "[v]" -map "[a]" -t $DUR -c:v libx264 -preset slow -crf 21 -maxrate 16M -bufsize 32M -profile:v high -pix_fmt yuv420p -r 30 -movflags +faststart -c:a aac -b:a 256k -ar 48000 "$OUT"
