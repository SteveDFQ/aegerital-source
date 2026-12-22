"""Merge the downloaded LiDAR tiles into the study window."""
import glob
from osgeo import gdal
gdal.UseExceptions()
for name, pat in (("dsm", "swisssurface3d"), ("dtm", "swissalti3d")):
    vrt = gdal.BuildVRT("", glob.glob(f"work/tiles/{pat}*.tif"))
    ds = gdal.Warp(f"work/{name}.tif", vrt, outputBounds=(2685000, 1219600, 2687000, 1221600), xRes=.5, yRes=.5, creationOptions=["COMPRESS=DEFLATE", "TILED=YES"])
    a = ds.ReadAsArray(); print(name, a.shape, a.min(), a.max())
