#!/bin/bash
# composite all frames over the plate, then grade into a camera-like clip
set -e
D=/home/user/1122/reel_sip_glass/sip3d
cd "$D"
python3 comp.py plate/plate_42_day.png 472
ffmpeg -v error -y -framerate 30 -i fr/o_%04d.jpg \
 -vf "eq=contrast=1.05:saturation=1.06:gamma=0.98,colorbalance=rs=0.02:bs=-0.02:rh=0.03:bh=-0.03,vignette=PI/5,noise=alls=5:allf=t,unsharp=5:5:0.4" \
 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p sip_build_3d.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 sip_build_3d.mp4
