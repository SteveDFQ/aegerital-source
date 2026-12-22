"""Coloured hill shading (cool shadows, warm light) and 10 m contours from the 0.5 m terrain model."""
import json
import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy import ndimage as nd
from skimage.measure import find_contours
OUT = "../site/aegerital/data"
dtm = np.load("work/dtm.npy"); z1 = dtm.reshape(2000, 2, 2000, 2).mean((1, 3))
def shade(z, az, alt=42):
    gy, gx = np.gradient(z); s = np.arctan(np.hypot(gx, gy)); a = np.arctan2(gy, -gx)
    al, azr = np.radians(alt), np.radians(90 - az)
    return np.sin(al) * np.cos(s) + np.cos(al) * np.sin(s) * np.cos(azr - a)
fine, broad = nd.gaussian_filter(z1, 1.2), nd.gaussian_filter(z1, 14)
s = .62 * shade(fine * 1.6, 315) + .16 * shade(fine * 1.5, 270) + .22 * shade(broad * 2.0, 315)
s -= np.median(s)
dark = np.clip(-s / .34, 0, 1) ** 1.15; light = np.clip(s / .26, 0, 1) ** .9
rgba = np.zeros((2000, 2000, 4), "float32")
rgba[..., :3] = np.where((s < 0)[..., None], (52, 84, 108), (255, 243, 176))
rgba[..., 3] = np.where(s < 0, dark * 104, light * 135)
Image.fromarray(rgba.astype("uint8"), "RGBA").save(f"{OUT}/relief.webp", quality=80, method=6, alpha_quality=80)
ll = Transformer.from_crs(2056, 4326, always_xy=True).transform
E0, N0, E1, N1 = 2685000, 1219600, 2687000, 1221600
corners = [[round(v, 7) for v in ll(*p)] for p in ((E0, N1), (E1, N1), (E1, N0), (E0, N0))]
sm = nd.gaussian_filter(z1, 4); feats = []
for lev in range(720, 970, 10):
    for c in find_contours(sm, lev):
        if len(c) < 60: continue
        c = c[::6] if len(c) > 40 else c
        lon, lat = ll(E0 + c[:, 1] + .5, N1 - c[:, 0] - .5)
        feats.append({"type": "Feature", "properties": {"e": lev, "i": int(lev % 50 == 0)}, "geometry": {"type": "LineString", "coordinates": [[round(a, 6), round(b, 6)] for a, b in zip(lon, lat)]}})
json.dump({"type": "FeatureCollection", "features": feats}, open(f"{OUT}/contours.geojson", "w"), separators=(",", ":"))
names = []
for layer, cls, p, g in json.load(open("work/names.json", encoding="utf8")):
    n = p.get("name", ""); k = {"area_name": "field", "transportation_name": "road"}.get(layer) or (cls if layer in ("place", "poi") else None)
    if k is None or k in ("pharmacy", "sports_centre", "isolated_dwelling") or n.endswith("hof") or "Privat" in n or (layer == "area_name" and g["type"] != "Point"): continue
    conv = lambda c: [round(v, 7) for v in ll(*c[:2])] if not hasattr(c[0], "__len__") else [conv(q) for q in c]
    names.append({"type": "Feature", "properties": {"name": n, "k": k}, "geometry": {"type": g["type"], "coordinates": conv(g["coordinates"])}})
json.dump({"type": "FeatureCollection", "features": names}, open(f"{OUT}/names.geojson", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
json.dump({"corners": corners}, open(f"{OUT}/sheet.json", "w")); print(corners, len(feats), len(names))
