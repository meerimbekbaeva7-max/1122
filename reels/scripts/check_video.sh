#!/bin/bash
# Step 6b. Final check: size, fps, frames, duration, loudness (target -13 LUFS, true peak <= -1).
F="$1"
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames -show_entries format=duration -of default=nw=1 "$F"
ffmpeg -hide_banner -nostats -i "$F" -af ebur128=peak=true -f null - 2>&1 | grep -A12 "Summary" | grep -E "I:|Peak:" | sed 's/^ */  /'
