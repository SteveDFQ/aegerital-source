#!/bin/bash
# usage: shots.sh name "query#hash" [w h] ... one browser per shot, all at the same time
ROOT="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"
cd "$ROOT/novisad/work"
U="http://127.0.0.1:8765/aegerital/"; O="$ROOT/aegerital/work"
while [ $# -gt 0 ]; do
  node shot.mjs "[{\"url\":\"$U$2\",\"out\":\"$O/$1.jpg\",\"wait\":4500,\"w\":${3:-1400},\"h\":${4:-860}}]" &
  shift 4
done
wait
