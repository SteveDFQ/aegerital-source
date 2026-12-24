# Ägerital: from photo to map

A map of 4 km² in the Ägeri valley, Switzerland, drawn from open swisstopo data: LiDAR heights and an aerial photo. It shows 7,066 trees in 2D and 3D. You can also draw a field on it and see how much of it can be fertilised once you keep your distance from streams, hedges and woods.

[Open the map](https://stevedfq.github.io/aegerital/) · [more about the project](https://stevedfq.github.io/#aegerital)

![The aerial photo on the left, the map on the right](img/compare.jpg)

I worked on the tree detection together with a friend, starting from his pasture survey code. There is no trained model in it, only rules about height, size, shape and colour.

## How good is it?

I checked 100 points by hand in QGIS. In the random sample, 84 of 86 trees were real. I also compared the result with the official Swiss map: 81% of its 2,243 single trees were found, within 4 m.

The points and the QGIS project are in `provera/`, which is Serbian for "check".

![The same valley in 3D](img/3d.jpg)

## How to run it

You need Python 3.13 with numpy, scipy, scikit-image, shapely, rasterio, pyproj, pillow and mapbox-vector-tile. Four scripts use GDAL or QGIS, so I ran those with the Python that comes with QGIS 3.44: `fetch.py`, `mosaic.py`, `tonpy.py` and `make_review_project.py`.

1. `fetch.py` downloads the swisstopo data for the 2 × 2 km window
2. `mosaic.py` and `tonpy.py` join it and save it as arrays in `work/`
3. `vectors.py` gets buildings, roads, streams and land cover from the swisstopo base map
4. `detect.py` finds the trees, and `conif.py` measures the colour of each crown
5. `review_points.py` picks the 100 points to check, and `make_review_project.py` builds the QGIS project for it
6. `build_data.py` applies my corrections, picks out the conifers by their dark green crowns and writes the layers for the web map. It reads the checked points from `provera/provera.gpkg`, so copy `provera/review_points.gpkg` to that name first
7. `build_relief.py` draws the relief and the contours

The web page itself is in my [portfolio repo](https://github.com/SteveDFQ/SteveDFQ.github.io/tree/main/aegerital). The other files here are for that site: its text, its pictures, the 3D trees and a few browser tests.

Data © swisstopo. The world map in `bg/` is drawn from Natural Earth (public domain).
