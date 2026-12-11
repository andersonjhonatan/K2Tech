#!/bin/bash
# montar.sh N -> public/instagram/tresk-institucional-N.mp4 (abertura + corpo + mix)
N=$1; P=/home/claude/k2tech/public/instagram; A=$P/tresk-abertura.mp4
ffmpeg -y -v error -i $A -i /tmp/claude-0/i$N-corpo.mp4 -i audio/mix$N.wav -filter_complex "[0:v]fps=30,format=yuv420p,setpts=PTS-STARTPTS[v0];[0:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st=4.75:d=0.2,asetpts=PTS-STARTPTS[a0];[1:v]fps=30,format=yuv420p,setpts=PTS-STARTPTS[v1];[2:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $P/tresk-institucional-$N.mp4
ffmpeg -y -v error -ss 1.6 -i /tmp/claude-0/i$N-corpo.mp4 -frames:v 1 -q:v 2 $P/tresk-institucional-$N-capa.jpg
ffprobe -v error -show_entries format=duration,size -of compact $P/tresk-institucional-$N.mp4
