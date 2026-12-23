# Ägerital: from photo to map (source)

Processing scripts behind Project 03 on https://stevedfq.github.io/#aegerital.
The web page itself lives in the portfolio repo (`site/aegerital/`).

The tree detection is adapted from a friend's pasture survey pipeline, used and published with permission. Built with AI assistance.

## Order
1. `fetch.py`: download swisstopo tiles for the 2 × 2 km window (LV95 E 2685000–2687000, N 1219600–1221600)
2. `mosaic.py`, `tonpy.py`: mosaic the photo and heights, save arrays to `work/`
3. `vectors.py`: swisstopo base map vectors (buildings, roads, streams, land cover)
4. `detect.py`, `conif.py`: canopy height (surface minus ground), tree crowns, conifer or broadleaf
5. `review_points.py`, `make_review_project.py`: 100 points for the hand check in QGIS (`provera/`)
6. `build_data.py`: applies the review, writes the web layers, the strip at 3–50 m and the 1 m grid `field.png`, plus `stats.json`
7. `build_relief.py`: the relief image
8. `put_section.py`: fills `section.html` and writes the portfolio section
9. `hero.sh`, `shots.sh`: portfolio images; `ui.mjs`, `page.mjs` and `tests/*.mjs`: browser checks (Chromium loaded by `browser.mjs`)

`bg/world_bg.py` draws the old-chart world map in the portfolio margins from Natural Earth.

Python: the `novisad/.venv`. QGIS 3.44 for the review project.

## Hand review
`provera/review_points.gpkg`: the 100 checked points (control sample 84 of 86 correct). The QGIS project is `provera/Provera stabala.qgz`.

Data © swisstopo. Natural Earth is public domain.
