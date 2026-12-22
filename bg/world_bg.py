"""Old-chart world map for the side margins of the portfolio, drawn from Natural Earth (public domain)."""
import math
import json
from shapely.geometry import shape, box, Point
from shapely.ops import unary_union
W0, W1, S, N, K = -125, 155, -58, 78, 10          # window in degrees, 10 px per degree
X = lambda lon: (lon - W0) * K
Y = lambda lat: (N - lat) * K
if True:
    src = json.load(open("aegerital/bg/countries.geojson", encoding="utf8"))["features"]
    land = unary_union([shape(f["geometry"]).buffer(0) for f in src])
land = land.intersection(box(W0 - 5, S - 5, W1 + 5, N + 5))
land = unary_union([p for p in getattr(land, "geoms", [land]) if p.area > .6]).simplify(.18)
def path(g):
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < .3: continue
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            out.append("M" + "L".join(f"{X(x):.0f},{Y(y):.0f}" for x, y in c) + "Z")
    return "".join(out)
ripples = [(land.buffer(d).simplify(.25), op) for d, op in ((.7, .55), (1.5, .35), (2.5, .2))]
roses = [(-38, 22), (75, -28), (-100, -30), (140, 40)]
rh = []
for lon, lat in roses:
    for i in range(16):
        a = i * math.pi / 8
        rh.append(f"M{X(lon):.0f},{Y(lat):.0f}L{X(lon) + 3000 * math.cos(a):.0f},{Y(lat) + 3000 * math.sin(a):.0f}")
def rose(lon, lat, r):
    cx, cy, s = X(lon), Y(lat), []
    for i in range(8):
        a, big = i * math.pi / 4 - math.pi / 2, i % 2 == 0
        R = r if big else r * .55
        l, rr = a - math.pi / (8 if big else 6), a + math.pi / (8 if big else 6)
        q = r * .16
        tip = (cx + R * math.cos(a), cy + R * math.sin(a))
        s.append(f'<path d="M{cx:.0f},{cy:.0f}L{cx + q * math.cos(l):.1f},{cy + q * math.sin(l):.1f}L{tip[0]:.1f},{tip[1]:.1f}Z" fill="#9c8460"/>')
        s.append(f'<path d="M{cx:.0f},{cy:.0f}L{cx + q * math.cos(rr):.1f},{cy + q * math.sin(rr):.1f}L{tip[0]:.1f},{tip[1]:.1f}Z" fill="#e9dfc8" stroke="#9c8460" stroke-width="1"/>')
    s.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r * .72:.0f}" fill="none" stroke="#9c8460" stroke-width="1"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r * .78:.0f}" fill="none" stroke="#9c8460" stroke-width=".6"/>')
    s.append(f'<text x="{cx:.0f}" y="{cy - r - 8:.0f}" text-anchor="middle" font-family="Georgia,serif" font-size="22" fill="#9c8460">N</text>')
    return "".join(s)
w, h = X(W1), Y(S)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" preserveAspectRatio="xMidYMid slice">
<g fill="none" stroke="#c9b993" stroke-width=".8" opacity=".7"><path d="{''.join(rh)}"/></g>
<g fill="none" stroke="#a89470" stroke-width="1">{''.join(f'<path d="{path(g)}" opacity="{op}"/>' for g, op in ripples)}</g>
<path d="{path(land)}" fill="#e9dfc8" stroke="#8f7652" stroke-width="1.3" stroke-linejoin="round"/>
{rose(-38, 22, 70)}{rose(75, -28, 55)}
</svg>'''
open("site/img/world-bg.svg", "w", encoding="utf8").write(svg)
print("svg KB", len(svg) // 1024)
