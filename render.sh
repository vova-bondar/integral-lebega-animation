#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

quality="${1:--ql}"
case "$quality" in
  -ql) folder=480p15 ;;
  -qm) folder=720p30 ;;
  -qh) folder=1080p60 ;;
  -qk) folder=2160p60 ;;
  *) echo "Не знаю качество $quality, есть -ql, -qm, -qh и -qk" >&2; exit 1 ;;
esac

mkdir -p media
list=media/concat.txt
: > "$list"
while read -r file scene; do
  [ -z "$file" ] && continue
  manim "$quality" "$file" "$scene"
  echo "file '$PWD/media/videos/${file%.py}/$folder/$scene.mp4'" >> "$list"
done < scenes.txt

ffmpeg -y -v error -f concat -safe 0 -i "$list" -c copy "media/lebesgue_$folder.mp4"
echo "Готово: media/lebesgue_$folder.mp4"
