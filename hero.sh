#!/bin/bash
# Render the portfolio images of the Ägerital map from the local server.
ROOT="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"
cd "$ROOT/novisad/work"
U="http://127.0.0.1:8765/aegerital/"; O="$ROOT/site/img"
H="#stage{left:0!important}.panel,.maplibregl-ctrl-top-right,.maplibregl-ctrl-scale{display:none!important}.mtlogo{left:12px!important}"
s(){ timeout 50 node shot.mjs "[{\"url\":\"$U$2\",\"out\":\"$O/$1.jpg\",\"wait\":5000,\"w\":$3,\"h\":$4,\"dpr\":$5,\"q\":84,\"hide\":\"$H\"}]" </dev/null | cut -c1-160 & }
s ae_compare "?zone=0&field=0#16.35/47.1289/8.5797" 1120 600 1.8
s ae_3d "?view=3d&show=map&zone=0&field=0#16.35/47.1262/8.5690/-52/67" 1120 560 1.8
wait
s ae_forest "?view=3d&show=map&zone=0&field=0#17.1/47.1258/8.5607/-75/64" 780 560 1.5
s ae_sheet "?show=map&zone=0&field=0#14.5/47.1308/8.5722" 780 700 1.5
s ae_close "?show=map&zone=0&field=0#17.8/47.1277/8.5806" 780 700 1.5
wait
