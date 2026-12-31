#!/bin/bash
# Puts a track under a finished wall film and retimes the picture to its beat (15 frames = one beat, so frame rate = BPM / 4). The picture is copied, not re-encoded.
# <scratch> <film.mp4> <Track (in scratch/rk)> <bpm> <start s> <out.mp4>    Owner's pick for Rock: Chipper 116.98 43.34
S=$1; v=$2; f=$3; bpm=$4; at=$5; o=$6
N=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$v")
D=$(python3 -c "print(round($N/($bpm/4),3))"); K=$(python3 -c "print(24/($bpm/4))"); FO=$(python3 -c "print($D-.5)")
A="afade=t=in:d=0.02,afade=t=out:st=$FO:d=0.5"
I=$(ffmpeg -hide_banner -ss $at -t $D -i $S/rk/$f.mp3 -af "$A,ebur128" -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-15-($I),2))")
ffmpeg -v error -y -itsscale $K -i "$v" -ss $at -t $D -i $S/rk/$f.mp3 -map 0:v -map 1:a -c:v copy -af "$A,volume=${G}dB,alimiter=limit=0.8:level=0" -ar 48000 -ac 2 -c:a aac -b:a 256k -movflags +faststart -shortest "$o"
echo "$f in=$I gain=$G $(ffprobe -v error -show_entries stream=duration,nb_frames,avg_frame_rate -of csv=p=0 "$o" | tr '\n' ' ') $(ffmpeg -hide_banner -i "$o" -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2 | tr -s ' \n' ' ')"
