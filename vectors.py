"""Official vectors for the study area from the swisstopo base map tiles (swissTLM3D), clipped and dissolved."""
import collections, gzip, json, math, urllib.request
from concurrent.futures import ThreadPoolExecutor
import mapbox_vector_tile as mvt
from pyproj import Transformer
from shapely.geometry import shape, mapping, box
from shapely.ops import transform, unary_union, linemerge
from shapely import make_valid, set_precision
E0, N0, E1, N1 = 2685000, 1219600, 2687000, 1221600
AREA = box(E0, N0, E1, N1)
Z = 14
merc2lv = Transformer.from_crs(3857, 2056, always_xy=True).transform
lv2ll = Transformer.from_crs(2056, 4326, always_xy=True)
HALF = 20037508.342789244
SIZE = 2 * HALF / 2 ** Z
def tile(lon, lat):
    n = 2 ** Z
    return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
c = [lv2ll.transform(e, n) for e in (E0, E1) for n in (N0, N1)]
xs, ys = zip(*(tile(*p) for p in c))
def get(t):
    x, y = t
    u = f"https://vectortiles.geo.admin.ch/tiles/ch.swisstopo.base.vt/v1.0.0/{Z}/{x}/{y}.pbf"
    d = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "map-research/1.0", "Accept-Encoding": "gzip"}), timeout=40).read()
    if d[:2] == b"\x1f\x8b": d = gzip.decompress(d)
    out = []
    for name, layer in mvt.decode(d, default_options={"y_coord_down": True}).items():
        k = SIZE / layer["extent"]
        # clip to the tile so that the buffered copies in neighbouring tiles do not double up
        tb = box(0, 0, layer["extent"], layer["extent"])
        for f in layer["features"]:
            g = make_valid(shape(f["geometry"])).intersection(tb)
            if g.is_empty: continue
            g = transform(lambda a, b, z=None: merc2lv(-HALF + x * SIZE + a * k, HALF - y * SIZE - b * k) if not hasattr(a, "__len__") else
                          merc2lv([-HALF + x * SIZE + i * k for i in a], [HALF - y * SIZE - j * k for j in b]), g)
            out.append((name, f["properties"], g))
    return out
tiles = [(x, y) for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1)]
with ThreadPoolExecutor(6) as p: feats = [f for r in p.map(get, tiles) for f in r]
groups = collections.defaultdict(list); names = []
for name, pr, g in feats:
    g = g.intersection(AREA)
    if g.is_empty: continue
    cl, sub = pr.get("class", ""), pr.get("subclass", "")
    if name in ("building", "landcover", "landuse", "water"): groups[name, cl, sub].append(g.buffer(.05))
    elif name in ("transportation", "waterway"): groups[name, cl, sub if name == "transportation" else str(pr.get("brunnel", ""))].append(g)
    elif name == "landcover_pt": groups[name, cl, sub].append(g)
    elif pr.get("name"): names.append({"layer": name, "class": cl, "name": pr["name"], "name_props": {k: v for k, v in pr.items() if k.startswith("name")}, "geom": mapping(g)})
out = []
for (name, cl, sub), gs in groups.items():
    u = unary_union(gs)
    if "Line" in u.geom_type or name in ("transportation", "waterway"):
        u = unary_union([x for x in getattr(u, "geoms", [u]) if x.geom_type == "LineString"])
        try: u = linemerge(u) if u.geom_type == "MultiLineString" else u
        except ValueError: pass
    for g in getattr(u, "geoms", [u]):
        if not g.is_empty: out.append({"layer": name, "class": cl, "sub": sub, "geom": mapping(set_precision(g, .01))})
json.dump({"features": out, "names": names}, open("work/swisstopo.json", "w", encoding="utf8"))
print(len(tiles), "tiles"); print(collections.Counter((o["layer"], o["class"], o["sub"]) for o in out)); print([(n["layer"], n["name"]) for n in names][:70])
