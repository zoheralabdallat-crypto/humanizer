#!/usr/bin/env bash
# One step from the song to the final 4-year reel.
# Usage: make_final_v2.sh <song audio or screen recording> <footage_dir> <work_dir> <out.mp4> [song_start_seconds]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
song="$1"; foot="$2"; work="$3"; out="$4"; start="${5:-0}"
read -r bpm off < <(python3 "$here/beat_sync.py" "$song" "$start" | awk '/^V2 /{print $2, $3}')
echo "song: ${bpm} BPM, first downbeat ${off} s"
python3 "$here/build_v2.py" "$foot" "$work" "$out" "$bpm" "$off"
echo "FINAL_OK $out"
