#!/bin/bash
# render.sh <workdir> <voice> <out>
cd "$1"; D=46.2; V="$2"; OUT="$3"
ffmpeg -v error -y -i fg.mp4 -i "$V" -i music.wav -i sfx.wav -f lavfi -i "color=c=0xE62020:s=1080x10:r=30" -filter_complex "
[0:v]fps=30,hqdn3d=1.5:1.5:3:3,scale=1080:1920:flags=lanczos,unsharp=5:5:0.8:3:3:0.0,eq=contrast=1.07:saturation=1.15:gamma=0.98,vignette=PI/5,format=yuv420p,
drawbox=x=0:y=0:w=1080:h=430:color=black@0.30:t=fill[v1];
[4:v]format=rgba[bar];[v1][bar]overlay=x='-W+W*t/$D':y=H-10:eval=frame[v2];
[v2]ass=subs.ass,fade=t=in:st=0:d=0.3,fade=t=out:st=45.6:d=0.6,format=yuv420p[v];
[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,apad=whole_dur=46.4,loudnorm=I=-16:TP=-1.5:LRA=9,atrim=0:46.4,asplit[voice][sc];
[2:a]volume=0.5[mus];[mus][sc]sidechaincompress=threshold=0.03:ratio=4:attack=40:release=500[duck];
[3:a]apad=whole_dur=46.4,atrim=0:46.4,volume=0.35[sfx];
[voice][duck][sfx]amix=inputs=3:duration=longest:normalize=0,atrim=0:$D,loudnorm=I=-14:TP=-1.0:LRA=11,apad=whole_dur=$D,atrim=0:$D[aout]" \
-map "[v]" -map "[aout]" -c:v libx264 -preset medium -crf 18 -profile:v high -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t $D "$OUT"
