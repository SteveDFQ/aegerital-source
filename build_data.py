"""Turn detections and official vectors into the web map layers (GeoJSON) and the 3D tree table."""
import json, os, sqlite3
import numpy as np
from collections import defaultdict
from pyproj import Transformer
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from shapely import make_valid, set_precision, coverage_union_all
from shapely.geometry import shape, mapping, box, Point, MultiPoint, Polygon, LineString
from shapely.ops import unary_union, linemerge
from rasterio import features as rf
from rasterio.transform import from_origin
E0, N0, E1, N1, R = 2685000, 1219600, 2687000, 1221600, .5
OUT = "../site/aegerital/data"; os.makedirs(OUT, exist_ok=True)
AREA = box(E0, N0, E1, N1)
ll = Transformer.from_crs(2056, 4326, always_xy=True)
def proj(c):
    if not hasattr(c[0], "__len__"):
        x, y = ll.transform(c[0], c[1]); return [round(x, 7), round(y, 7)]
    return [proj(p) for p in c]
def save(name, feats):
    fc = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": p, "geometry": {"type": m["type"], "coordinates": proj(m["coordinates"])}} for p, m in ((p, mapping(g)) for p, g in feats if not g.is_empty)]}
    s = json.dumps(fc, ensure_ascii=False, separators=(",", ":")); open(f"{OUT}/{name}.geojson", "w", encoding="utf8").write(s); print(f"{name:12} {len(fc['features']):6} {len(s)//1024:6} KB")
parts = lambda g, t: [x for x in getattr(g, "geoms", [g]) if x.geom_type == t and not x.is_empty]
V = json.load(open("work/swisstopo.json", encoding="utf8")); F = V["features"]
geo = lambda layer, cls=None, sub=None: [shape(f["geom"]) for f in F if f["layer"] == layer and (cls is None or f["class"] in cls) and (sub is None or f["sub"] in sub)]
T = dict(np.load("work/trees2.npz")); st = T["status"].astype(object); drop = set()
if os.path.exists("provera/provera.gpkg"):
    q = sqlite3.connect("file:provera/provera.gpkg?mode=ro", uri=True).execute('select tree_id, drvo, grupa from "PROVERA"').fetchall()
    for i, d, g in q: st[i] = "keep" if d else "reject"
    ctl = [d for _, d, g in q if g == "kontrola"]; print("review: control sample correct", sum(map(bool, ctl)), "of", len(ctl), "| doubtful kept", sum(bool(d) for _, d, g in q if g != "kontrola"))
core = np.load("work/core.npy"); T["cb"] = core[:, 1]; T["cg"] = core[:, 2] / np.maximum(core[:, 1], .05)
ok = (st == "keep") & (T["h"] < 46); X = {k: T[k][ok] for k in ("x", "y", "h", "r", "kind", "exg", "bright", "town", "cb", "cg")}; P = np.c_[X["x"], X["y"]]
chm, dtm = np.load("work/chm.npy"), np.load("work/dtm.npy"); km = np.load("work/kmap.npy"); built = np.load("work/built.npy")
rc = lambda P: (np.clip(((N1 - P[:, 1]) / R).astype(int), 0, 3999), np.clip(((P[:, 0] - E0) / R).astype(int), 0, 3999))
gt = from_origin(E0, N1, R, R)
def polys(m, minarea, simp, grow=0):
    g = unary_union([shape(s) for s, v in rf.shapes(m.astype("uint8"), mask=m, transform=gt)])
    g = g.buffer(1.2 + grow).buffer(-1.2).simplify(simp)
    return [p for p in parts(make_valid(g), "Polygon") if p.area >= minarea]
bld = unary_union(geo("building", sub=None))
wood_off = unary_union([g.buffer(.1) for g in geo("landcover", ("wood",), ("forest",))])
woods = unary_union(polys(nd.binary_closing(km == 4, iterations=3), 600, 1.0, .5)).difference(bld)
rows = unary_union(polys(km == 3, 25, .5, .4)).difference(bld)
# conifers keep dark green needles in the spring photo, broadleaf crowns are still bare and grey-brown
con = (X["cb"] < .27) & (X["cg"] > -.04) & (X["h"] > 5)
# orchards: at least eight small broadleaf trees, each within 14 m of another, on open grass
brook = unary_union([g.buffer(14) for g in geo("waterway") + geo("water")])
bank = np.array([brook.contains(Point(p)) for p in P])
cand = np.flatnonzero(~bank & (X["kind"] <= 2) & ~con & (X["h"] < 11) & ~X["town"]); tr = cKDTree(P[cand]); par = np.arange(len(cand))
def root(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for a, b in tr.query_pairs(14): par[root(a)] = root(b)
grp = defaultdict(list)
for i in range(len(cand)): grp[root(i)].append(cand[i])
road = unary_union([g.buffer(2.6) for g in geo("transportation", ("minor", "secondary", "primary", "track"))])
orch, inorch = [], np.zeros(len(P), bool)
for g in grp.values():
    if len(g) < 8: continue
    h = unary_union([Point(p).buffer(9) for p in P[g]]).buffer(4).buffer(-7).difference(unary_union([bld.buffer(2), road, rows, woods]))
    h = [p.simplify(.6) for p in parts(h.buffer(-1).buffer(1), "Polygon") if p.area > 500]
    if h: orch += h; inorch[g] = True
print("orchards", len(orch), "trees in them", int(inorch.sum()), "conifers", int(con.sum()), "of", len(P))
W = [(f["class"], f["sub"], shape(f["geom"])) for f in F if f["layer"] == "waterway"]
print({(c, s) for c, s, _ in W})
river = unary_union(geo("water", ("river",))); stream = [(c, s, g) for c, s, g in W if c in ("stream", "river")]
openw = [g for c, s, g in stream if s != "tunnel"]
lake = unary_union([g for g in geo("water", ("lake",))])
# planning buffer of 10 m along surface water, hedges and woods (the Swiss legal minimum is 3 m: ORRChem annex 2.6, 3.3.1)
BUF = 10
wz = unary_union([river.buffer(BUF), lake.buffer(BUF)] + [g.buffer(BUF + .6) for g in openw])
hz = unary_union([rows.buffer(BUF), woods.buffer(BUF)])
sealed = unary_union([bld.buffer(.5), road, unary_union([g.buffer(4) for g in geo("landuse", ("residential", "parking", "school", "cemetery", "sports", "pitch"))])])
wz2 = wz.difference(unary_union([sealed, river, lake])); hz2 = hz.difference(unary_union([sealed, wz, river, lake, woods, rows]))
wz2, hz2 = wz2.difference(woods).simplify(.4), hz2.simplify(.4)
# grassland that can be measured: green, open and outside the town
rgb = np.load("work/rgb05.npy").astype("float32") / 255; ex = nd.uniform_filter(2 * rgb[1] - rgb[0] - rgb[2], 9)
grass = (ex > .05) & (chm < 2) & ~built; grass = nd.binary_closing(nd.binary_opening(grass, iterations=3), iterations=5)
seal = rf.rasterize([(sealed, 1)], out_shape=grass.shape, transform=gt) > 0; grass &= ~seal
zone = rf.rasterize([(wz2, 1), (hz2, 1)], out_shape=grass.shape, transform=gt) > 0
stats = dict(area_ha=400, trees=int(len(P)), conifers=int(con.sum()), tallest=round(float(X["h"].max()), 1), orchards=len(orch), orchard_trees=int(inorch.sum()), hedges_km=0, streams_km=round(sum(g.length for g in openw) / 1000, 1), buildings=0, grass_ha=round(float(grass.sum()) / 4e4, 1), zone_ha=round(float((grass & zone).sum()) / 4e4, 1), official=0, low=round(float(dtm.min())), high=round(float(dtm.max())))
off = np.array([f["geom"]["coordinates"] for f in F if f["layer"] == "landcover_pt"]); d, _ = cKDTree(P).query(off); stats["official"] = len(off); stats["found_pct"] = round(100 * float((d < 4).mean()))
save("woods", [({}, g) for g in parts(woods, "Polygon")]); save("rows", [({}, g) for g in parts(rows, "Polygon")]); save("orchards", [({"n": 1}, g) for g in orch])
save("zones", [({"k": "water"}, g) for g in parts(wz2, "Polygon") if g.area > 4] + [({"k": "hedge"}, g) for g in parts(hz2, "Polygon") if g.area > 4])
# the same strip at every slider width, and a 1 m grid (distance to the nearest stream, hedge or wood + grassland) for field sums in the browser
WS = [3, 5, 10, 15, 20, 30, 50]; stats["widths"] = WS; stats["zone_by_w"] = {}
for w in WS:
    a_ = unary_union([river.buffer(w), lake.buffer(w)] + [g.buffer(w + .6) for g in openw]); b_ = unary_union([rows.buffer(w), woods.buffer(w)])
    a2 = a_.difference(unary_union([sealed, river, lake])).difference(woods).simplify(.4); b2 = b_.difference(unary_union([sealed, a_, river, lake, woods, rows])).simplify(.4)
    z = rf.rasterize([(a2, 1), (b2, 1)], out_shape=grass.shape, transform=gt) > 0
    stats["zone_by_w"][str(w)] = round(float((grass & z).sum()) / 4e4, 1)
    save(f"zones-{w}", [({"k": "water"}, g) for g in parts(a2, "Polygon") if g.area > 4] + [({"k": "hedge"}, g) for g in parts(b2, "Polygon") if g.area > 4])
feat = rf.rasterize([(g, 1) for g in parts(unary_union([river, lake, woods, rows] + [g.buffer(.6) for g in openw]), "Polygon")], out_shape=grass.shape, transform=gt) > 0
dist = nd.distance_transform_edt(~feat) * R
from PIL import Image
d1, g1 = dist[::2, ::2], grass[::2, ::2]
Image.fromarray(np.dstack([np.clip(np.round(d1 * 4), 0, 255).astype("uint8"), (g1 * 255).astype("uint8"), np.zeros_like(g1, "uint8")]), "RGB").save(f"{OUT}/field.png", optimize=True)
print("grid check (ha, vector vs 1 m grid):", {w: (stats["zone_by_w"][str(w)], round(float((g1 & (np.round(d1 * 4) <= w * 4)).sum()) / 1e4, 1)) for w in WS}, "grass", stats["grass_ha"], round(float(g1.sum()) / 1e4, 1), "png KB", os.path.getsize(f"{OUT}/field.png") // 1024)
B = [p for g in getattr(bld, "geoms", [bld]) for p in parts(g, "Polygon") if p.area > 6]; res = unary_union(geo("landuse", ("residential",)))
bf = []
ndsm = np.where(True, chm, 0)
for f in F:
    if f["layer"] != "building": continue
    g = shape(f["geom"]).simplify(.15)
    for p in parts(g, "Polygon"):
        if p.area < 6: continue
        m = rf.geometry_mask([p.buffer(-.5) if p.area > 25 else p], ndsm.shape, gt, invert=True); v = ndsm[m]
        h = float(np.percentile(v, 60)) if v.size else 3
        if f["class"] != "place_of_worship" and v.size and float((ex[m] > .05).mean()) > .4: h = min(h, 7)  # roof hidden under tree crowns: the surface shows the trees, not the roof
        bf.append(({"h": round(max(h, 2.2), 1), "k": "church" if f["class"] == "place_of_worship" else "farm" if not res.contains(p.centroid) else "house"}, p))
stats["buildings"] = len(bf); save("buildings", bf)
save("water", [({"k": "lake"}, g) for g in parts(lake, "Polygon")] + [({"k": "river"}, g) for g in parts(river, "Polygon")])
save("streams", [({"k": c, "t": s}, g.simplify(.3)) for c, s, g in stream])
save("roads", [({"k": f["class"], "s": f["sub"]}, shape(f["geom"]).simplify(.25)) for f in F if f["layer"] == "transportation"])
save("landuse", [({"k": f["class"] if f["layer"] == "landuse" else f["sub"]}, shape(f["geom"]).simplify(.4)) for f in F if (f["layer"] == "landuse") or (f["layer"] == "landcover" and f["sub"] in ("swamp", "allotments"))])
o = np.argsort(-P[:, 1]); r_, c_ = rc(P); ground = dtm[r_, c_]
L = np.array([ll.transform(*p) for p in P])
kindname = np.where(inorch, 2, np.where(con, 1, 0))
save("trees", [({"h": round(float(X["h"][i]), 1), "r": round(float(X["r"][i]), 1), "k": int(kindname[i]), "w": int(X["kind"][i] == 4)}, Point(P[i])) for i in o])
json.dump({"origin": [round(float(v), 7) for v in ll.transform((E0 + E1) / 2, (N0 + N1) / 2)], "t": [[round(float(L[i, 0]), 6), round(float(L[i, 1]), 6), round(float(ground[i]), 1), round(float(X["h"][i]), 1), round(float(X["r"][i]), 1), int(kindname[i])] for i in o]}, open(f"{OUT}/trees3d.json", "w"), separators=(",", ":"))
from math import pi
stats["hedges_km"] = round(sum(p.length / 2 for p in parts(rows, "Polygon")) / 1000, 1)
json.dump(stats, open(f"{OUT}/stats.json", "w")); print(stats)
json.dump([(n["layer"], n["class"], n["name_props"], n["geom"]) for n in V["names"]], open("work/names.json", "w", encoding="utf8"), ensure_ascii=False)
