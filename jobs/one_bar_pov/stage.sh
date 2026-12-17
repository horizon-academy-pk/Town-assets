#!/usr/bin/env bash
set -euo pipefail
dest="$RUNNER_TEMP/onebar"
mkdir -p "$dest/src/pov" "$dest/src/inkbeat/core"
cp jobs/one_bar_pov/{mix.py,scene.tsx,render.cjs,render.py} "$dest"
cp jobs/one_bar_pov/kit.tsx "$dest/src/inkbeat/core/"
cp pov3d-shorts/src/{BallGuy.tsx,refFace.ts} "$dest/src/pov/"
cp inkbeat-shorts/project/public/fonts/Poppins-ExtraBold.ttf "$dest/font.ttf"
cp music/no_signal_today.mp3 "$dest/song.mp3"
cp sfx/army/{pop_g1,boing_g1,radio_beep_1,phone_buzz_1,whoosh_2}.mp3 "$dest"
python pov3d-shorts/tools/song_curve.py "$dest/song.mp3" "$dest/song.json"
cd "$dest"
python mix.py
