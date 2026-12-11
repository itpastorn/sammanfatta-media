#!/bin/bash
# Tar ut en bildruta i högsta tillgängliga upplösning (upp till 1080p) direkt från YouTube.
# Användning: bash hd-bild.sh VIDEO-ID H:MM:SS utfil.jpg
id="$1"; t="$2"; ut="$3"
cache="${TMPDIR:-/tmp}/tmp-url-$id.txt"
if [ ! -s "$cache" ] || [ $(( $(date +%s) - $(stat -c %Y "$cache") )) -gt 10800 ]; then
  yt-dlp --no-update -g -f "bv*[height<=1080][ext=mp4]/bv*[height<=1080]" "https://www.youtube.com/watch?v=$id" 2>/dev/null | head -1 > "$cache"
fi
ffmpeg -loglevel error -ss "$t" -i "$(cat "$cache")" -frames:v 1 -q:v 2 -y "$ut" && echo "OK $ut"
