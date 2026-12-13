#!/bin/bash
# One command for the whole pipeline (see README.md):
#   ./reel.sh new <name>        — new project folder with templates
#   ./reel.sh voice <name> [N]  — ElevenLabs: the whole script in one request, N takes (paid!)
#   ./reel.sh pick <name>       — transcribe takes, compare with the script, pick the best, word timings
#   ./reel.sh mix <name>        — voice + music, ducking, -13 LUFS -> mix.wav
#   ./reel.sh timeline <name>   — scenes.json + words.json -> timeline.json
#   ./reel.sh stills <name>     — stills of every scene with the red safe-zone frame
#   ./reel.sh render <name>     — full render -> out/<name>.mp4
#   ./reel.sh check <name>      — length, frames, loudness of the finished file
set -e; cd "$(dirname "$0")"; CMD="$1"; N="$2"; P="public/projects/$N"
[ -z "$N" ] && { sed -n '2,11p' "$0"; exit 1; }
case "$CMD" in
 new) [ -e "$P" ] && { echo "уже есть: $P"; exit 1; }; cp -r templates/project "$P"; mkdir -p "$P/img" "$P/voice"; echo "создан $P — заполните script.txt, scenes.json, положите фото в img/ и музыку music.mp3";;
 voice) python3 scripts/tts_elevenlabs.py "$P" "${3:-4}";;
 pick) python3 scripts/check_takes.py "$P";;
 mix) scripts/mix_audio.sh "$P";;
 timeline) python3 scripts/build_timeline.py "$P";;
 stills) python3 scripts/stills.py "$P";;
 render) npx remotion render src/index.ts Reel "out/$N.mp4" --props="$P/timeline.json" --log=error && echo "готово: out/$N.mp4";;
 check) scripts/check_video.sh "out/$N.mp4";;
 *) sed -n '2,11p' "$0"; exit 1;;
esac
