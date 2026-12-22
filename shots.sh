#!/bin/bash
# usage: shots.sh name "query#hash" [w h] ... one browser per shot, all at the same time
cd /c/Users/Stefan/Documents/danube/novisad/work
U="http://127.0.0.1:8765/aegerital/"; O="C:/Users/Stefan/Documents/danube/aegerital/work"
while [ $# -gt 0 ]; do
  node shot.mjs "[{\"url\":\"$U$2\",\"out\":\"$O/$1.jpg\",\"wait\":4500,\"w\":${3:-1400},\"h\":${4:-860}}]" &
  shift 4
done
wait
