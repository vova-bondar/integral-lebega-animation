#!/usr/bin/env bash
# Рендерит все сцены из scenes.txt и склеивает их в один ролик.
#   ./render.sh            черновик 480p (-ql)
#   ./render.sh -qh        1080p
#   ./render.sh -qk        4K
set -euo pipefail
cd "$(dirname "$0")"
QUALITY="${1:--ql}"
case "$QUALITY" in
  -ql) DIR=480p15 ;; -qm) DIR=720p30 ;; -qh) DIR=1080p60 ;; -qk) DIR=2160p60 ;;
  *) echo "Неизвестное качество $QUALITY" >&2; exit 1 ;;
esac
LIST=media/concat.txt
mkdir -p media
: > "$LIST"
grep -v '^\s*#' scenes.txt | while read -r FILE SCENE; do
  [ -z "${FILE:-}" ] && continue
  manim "$QUALITY" "$FILE" "$SCENE"
  echo "file '$PWD/media/videos/${FILE%.py}/$DIR/$SCENE.mp4'" >> "$LIST"
done
OUT="media/lebesgue_${DIR}.mp4"
ffmpeg -y -v error -f concat -safe 0 -i "$LIST" -c copy "$OUT"
echo "Готово: $OUT"
