from osgeo import gdal
import numpy as np
for n in ("dsm", "dtm"): np.save(f"work/{n}.npy", gdal.Open(f"work/{n}.tif").ReadAsArray().astype("float32"))
np.save("work/rgb05.npy", gdal.Warp("", "work/ortho.tif", format="MEM", xRes=.5, yRes=.5, resampleAlg="average").ReadAsArray())
