"""Read a 2 x 2 km window of swisstopo open data (STAC, cloud optimised GeoTIFF) for the Aegeri valley."""
import json, sys, urllib.request
from osgeo import gdal
gdal.UseExceptions()
for k, v in (("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR"), ("GDAL_HTTP_TIMEOUT", "60")):
    gdal.SetConfigOption(k, v)
E0, N0, E1, N1 = 2685000, 1219600, 2687000, 1221600
STAC = "https://data.geo.admin.ch/api/stac/v0.9/collections/{}/items?bbox=8.552,47.118,8.592,47.146&limit=100"
SRC = {"dsm": ("ch.swisstopo.swisssurface3d-raster", "_0.5_2056_5728.tif", .5),
       "dtm": ("ch.swisstopo.swissalti3d", "_0.5_2056_5728.tif", .5),
       "ortho": ("ch.swisstopo.swissimage-dop10", "_0.1_2056.tif", .2)}
name = sys.argv[1]
coll, suffix, res = SRC[name]
url, best = STAC.format(coll), {}
while url:
    page = json.load(urllib.request.urlopen(url, timeout=40))
    for f in page["features"]:
        year, tile = f["id"].split("_")[-2:]
        e, n = (int(v) * 1000 for v in tile.split("-"))
        if e >= E1 or e + 1000 <= E0 or n >= N1 or n + 1000 <= N0:
            continue
        for key, asset in f["assets"].items():
            if key.endswith(suffix) and (tile not in best or year > best[tile][0]):
                best[tile] = (year, asset["href"])
    url = next((l["href"] for l in page.get("links", []) if l["rel"] == "next"), None)
print(name, {t: y for t, (y, _) in sorted(best.items())}, flush=True)
vrt = gdal.BuildVRT("", ["/vsicurl/" + u for _, u in best.values()])
gdal.Warp(f"work/{name}.tif", vrt, outputBounds=(E0, N0, E1, N1), xRes=res, yRes=res, multithread=False,
          resampleAlg="average" if name == "ortho" else "near", creationOptions=["COMPRESS=DEFLATE", "TILED=YES"])
print("ok", name)
