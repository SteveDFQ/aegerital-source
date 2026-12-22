"""Find single trees, tree rows, hedges and woods from LiDAR canopy height and the aerial photo.

Rule based, no trained model. Adapted for swisstopo data from a friend's pasture audit pipeline:
canopy height = surface model - terrain model, then size, shape and colour rules.
Every tree gets a status: keep, check (a person looks at it) or reject.
"""
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from shapely.geometry import shape
from skimage.feature import peak_local_max
from skimage.measure import regionprops
from skimage.segmentation import watershed

E0, N1, R = 2685000, 1221600, .5
MIN_H = 2.5
dsm, dtm = np.load("work/dsm.npy"), np.load("work/dtm.npy")
rgb = np.load("work/rgb05.npy").astype("float32") / 255
S = dsm.shape
chm = np.clip(dsm - dtm, 0, 55)
np.save("work/chm.npy", chm)
V = json.load(open("work/swisstopo.json", encoding="utf8"))["features"]
px = lambda pts: [((x - E0) / R, (N1 - y) / R) for x, y in pts]

def raster(sel, width=0):
    im = Image.new("L", (S[1], S[0])); d = ImageDraw.Draw(im)
    for f in V:
        if not sel(f): continue
        g = shape(f["geom"])
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon":
                d.polygon(px(p.exterior.coords), fill=1)
                for h in p.interiors: d.polygon(px(h.coords), fill=0)
            elif p.geom_type == "LineString": d.line(px(p.coords), fill=1, width=width)
    return np.array(im) > 0

built = raster(lambda f: f["layer"] == "building")
np.save("work/built.npy", built)
near_built = nd.distance_transform_edt(~built) * R
exg = 2 * rgb[1] - rgb[0] - rgb[2]
bright = rgb.mean(0)
veg = chm.copy(); veg[near_built < .75] = 0
tall = veg >= MIN_H
tall = nd.binary_opening(tall, iterations=1)
closed = nd.binary_closing(tall, iterations=3) | tall
lab, n = nd.label(closed, np.ones((3, 3)))
kind = np.zeros(n + 1, "uint8")     # 1 tree, 2 clump, 3 row / hedge, 4 wood
info = {}
for p in regionprops(lab):
    a = p.area * R * R
    if a < 3: continue
    skel_len = max(p.axis_major_length * R, p.perimeter * R / 2)
    width = a / skel_len
    k = 1
    if a >= 5000 and width >= 15: k = 4
    elif skel_len >= 35 and width < 15 and a / skel_len ** 2 < .28: k = 3
    elif a >= 400: k = 2
    kind[p.label] = k
    info[p.label] = (a, skel_len, width)
kmap = kind[lab]
np.save("work/kmap.npy", kmap)
smooth = nd.gaussian_filter(veg, 1.1)
pk = peak_local_max(np.where(kmap > 0, smooth, 0), min_distance=3, threshold_abs=MIN_H)
hh = chm[pk[:, 0], pk[:, 1]]
keep, order = np.ones(len(pk), bool), np.argsort(-hh)
tree = cKDTree(pk * R)
for i in order:                      # taller trees need more room: drop side peaks of one crown
    if keep[i]:
        for j in tree.query_ball_point(pk[i] * R, 1.6 + .11 * hh[i]):
            if j != i and hh[j] <= hh[i]: keep[j] = False
pk, hh = pk[keep], hh[keep]
mark = np.zeros(S, "int32"); mark[pk[:, 0], pk[:, 1]] = np.arange(1, len(pk) + 1)
crown = watershed(-smooth, mark, mask=(kmap > 0) & (veg > 1.8))
idx = np.arange(1, len(pk) + 1)
area = np.maximum(nd.sum(np.ones(S), crown, idx), 4) * R * R
g_ = nd.mean(exg, crown, idx); b_ = nd.mean(bright, crown, idx)
rough = np.sqrt(np.maximum(nd.mean((veg - nd.uniform_filter(veg, 3)) ** 2, crown, idx), 0))
k_ = kmap[pk[:, 0], pk[:, 1]]; nb = near_built[pk[:, 0], pk[:, 1]]
radius = np.clip(np.sqrt(area / np.pi), .8, 9)
status = np.full(len(pk), "keep", object); why = np.full(len(pk), "", object)
def mark_check(m, t): status[m] = "check"; why[m] = t
single = k_ != 4
mark_check(single & (rough < .22), "ravna povrsina: krov, vozilo ili sator?")
mark_check(single & (nb < 2.5) & (g_ < .02), "uz zgradu i nije zeleno")
mark_check(single & (b_ > .55), "svetla povrsina, ne lici na krosnju")
T = np.c_[E0 + pk[:, 1] * R, N1 - pk[:, 0] * R]
off = np.array([f["geom"]["coordinates"] for f in V if f["layer"] == "landcover_pt"])
wood = nd.binary_dilation(kmap == 4, iterations=8) | raster(lambda f: f["layer"] == "landcover" and f["class"] == "wood")
inw = lambda P: wood[np.clip(((N1 - P[:, 1]) / R).astype(int), 0, S[0]-1), np.clip(((P[:, 0] - E0) / R).astype(int), 0, S[1]-1)]
offo = off[~inw(off)]
for nm, m in (("keep", status == "keep"), ("keep+check", status != "reject")):
    P = T[m]; d, _ = cKDTree(P).query(offo); d2, _ = cKDTree(offo).query(P[~inw(P)])
    print(nm, "official outside woods", len(offo), "found within 4 m: %.1f%%" % (100 * (d < 4).mean()), "| mine near an official tree: %.1f%% of %d" % (100 * (d2 < 5).mean(), len(d2)))
print("patches", np.bincount(kind)); print("trees", len(pk), "by kind", np.bincount(k_), "status", {s: int((status == s).sum()) for s in set(status)}, {w: int((why == w).sum()) for w in set(why)})
np.savez("work/trees.npz", x=T[:, 0], y=T[:, 1], h=hh, r=radius, kind=k_, exg=g_, bright=b_, rough=rough, nb=nb, status=status.astype(str), why=why.astype(str))
im = Image.fromarray((rgb.transpose(1, 2, 0) * 255).astype("uint8")); d = ImageDraw.Draw(im)
col = {1: (255, 230, 0), 2: (255, 150, 0), 3: (0, 255, 120), 4: (120, 120, 255)}
for (r, c), k, s, rad in zip(pk, k_, status, radius):
    q = max(rad / R, 3); d.ellipse((c - q, r - q, c + q, r + q), outline=(255, 0, 90) if s == "check" else col[k], width=2 if s == "check" else 1)
for x, y in off: a, b = (x - E0) / R, (N1 - y) / R; d.line((a - 3, b, a + 3, b), fill=(255, 255, 255)); d.line((a, b - 3, a, b + 3), fill=(255, 255, 255))
im.save("work/over.png"); im.crop((1000, 1500, 2600, 2900)).save("work/o1.jpg"); im.crop((2400, 2300, 4000, 3700)).save("work/o2.jpg")
