"""Pick the points a person has to look at: doubtful trees on farmland plus a random control sample."""
import json
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import shape, Point
from shapely.ops import unary_union
from shapely import STRtree
D = dict(np.load("work/trees.npz")); n = len(D["x"]); P = np.c_[D["x"], D["y"]]
V = json.load(open("work/swisstopo.json", encoding="utf8"))["features"]
town = unary_union([shape(f["geom"]).buffer(5) for f in V if f["layer"] == "landuse" and f["class"] in ("residential", "parking", "school", "cemetery", "sports")])
off = np.array([f["geom"]["coordinates"] for f in V if f["layer"] == "landcover_pt"])
d_off, _ = cKDTree(off).query(P)
intown = np.array([town.contains(Point(p)) for p in P])
st, why = D["status"].astype(object), D["why"].astype(object)
thin = (D["kind"] != 4) & (D["r"] < 1.25) & (D["h"] > 6)
st[thin & (st == "keep")] = "check"; why[thin & (why == "")] = "visoko i usko: stub ili dalekovod?"
c = st == "check"
st[c & (d_off < 3)] = "keep"                    # an official tree stands there
st[(st == "check") & intown] = "reject"         # gardens and yards in town: leave out when in doubt
st[(st == "check") & (D["kind"] == 4)] = "keep"
edge = (np.abs(P[:, 0] - 2686000) > 990) | (np.abs(P[:, 1] - 1220600) > 990)
todo = np.flatnonzero((st == "check") & ~edge)
pool = np.flatnonzero((st == "keep") & np.isin(D["kind"], (1, 2)) & ~intown & ~edge)
rng = np.random.default_rng(7); sample = rng.choice(pool, 100 - len(todo), replace=False)
print("doubtful", len(todo), {w: int((why[todo] == w).sum()) for w in set(why[todo])}, "| pool", len(pool), "in town", int(intown.sum()))
rows = [dict(id=int(i), x=float(P[i, 0]), y=float(P[i, 1]), h=round(float(D["h"][i]), 1), grupa="sumnjivo", razlog=str(why[i]), drvo=False) for i in todo]
rows += [dict(id=int(i), x=float(P[i, 0]), y=float(P[i, 1]), h=round(float(D["h"][i]), 1), grupa="kontrola", razlog="nasumican uzorak", drvo=True) for i in sample]
rows.sort(key=lambda r: (r["grupa"] != "sumnjivo", round(r["y"] / -250), r["x"]))
json.dump(rows, open("work/review.json", "w"))
np.savez("work/trees2.npz", **{k: v for k, v in D.items() if k not in ("status", "why")}, status=st.astype(str), town=intown, d_off=d_off)
