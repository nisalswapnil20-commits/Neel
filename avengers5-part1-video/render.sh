#!/bin/bash
# render.sh <workdir> <voice> <out>  -> 2160x3840 4K vertical, no captions/overlays
cd "$1"; D=133.2; V="$2"; OUT="$3"
ffmpeg -v error -y -i fg.mp4 -i "$V" -i music.wav -i sfx.wav -filter_complex "
[0:v]fps=30,scale=1440:2560:flags=lanczos,cas=0.55,scale=2160:3840:flags=lanczos,unsharp=7:7:0.6:5:5:0.0,eq=contrast=1.05:saturation=1.1:gamma=0.98,fade=t=in:st=0:d=0.3,fade=t=out:st=132.4:d=0.8,format=yuv420p[v];
[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,apad=whole_dur=133.6,loudnorm=I=-16:TP=-1.5:LRA=9,atrim=0:133.6,asplit[voice][sc];
[2:a]volume=0.45[mus];[mus][sc]sidechaincompress=threshold=0.03:ratio=4:attack=40:release=500[duck];
[3:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=133.6,atrim=0:133.6,volume=0.35[sfx];
[voice][duck][sfx]amix=inputs=3:duration=longest:normalize=0,atrim=0:$D,loudnorm=I=-14:TP=-1.0:LRA=11,apad=whole_dur=$D,atrim=0:$D[aout]" \
-map "[v]" -map "[aout]" -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 28M -profile:v high -level 5.2 -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t $D "$OUT"
