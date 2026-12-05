#!/bin/bash
# Full pipeline: ./make.sh <config name> <voice.mp3> <output.mp4> <work dir> <clips dir> <hd photos dir>
set -e
cd "$(dirname "$0")"
N=$1; VOICE=$2; OUT=$3; WK=$4; CL=$5; PH=$6
CFG=configs/$N.json; DUR=$(python3 -c "import json;print(json.load(open('$CFG'))['end'])")
mkdir -p $WK/build $WK/ov
python3 bg.py $CFG $CL $PH $WK/build
node rend.js $CFG $WK/ov
python3 audio.py $WK/ov/keys.json $WK/build $CFG
./compose.sh $WK/build $WK/ov "$VOICE" "$OUT" $DUR
