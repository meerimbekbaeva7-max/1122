#!/bin/bash
# Step 6. Voice + music: music quieter and ducked under the voice, loudness -13 LUFS (Reels norm).
# usage: mix_audio.sh <project_dir>   (uses voice.mp3 and music.mp3/music.wav if present) -> mix.wav
set -e; P="$1"; cd "$P"
M=$(ls music.* 2>/dev/null | head -1 || true)
DV=$(ffprobe -v error -show_entries format=duration -of csv=p=0 voice.mp3); T=$(python3 -c "print(round($DV+1.8,2))")
if [ -n "$M" ]; then
 ffmpeg -v error -y -i voice.mp3 -stream_loop -1 -i "$M" -filter_complex \
 "[0:a]aresample=48000,adelay=300|300,apad=pad_dur=1.5,asplit=2[v][sc];[1:a]aresample=48000,volume=0.32,atrim=0:$T,afade=t=in:d=0.6,afade=t=out:st=$(python3 -c "print($T-1.6)"):d=1.6[m];\
[m][sc]sidechaincompress=threshold=0.04:ratio=8:attack=15:release=450[md];[v][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-13:TP=-1.5:LRA=9" -ar 48000 mix.wav
else
 ffmpeg -v error -y -i voice.mp3 -af "aresample=48000,adelay=300|300,apad=pad_dur=1.5,loudnorm=I=-13:TP=-1.5:LRA=9" -ar 48000 mix.wav
fi
echo "mix.wav готов ($(ffprobe -v error -show_entries format=duration -of csv=p=0 mix.wav) с)"
