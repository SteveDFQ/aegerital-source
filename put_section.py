"""Write the Ägerital section into the portfolio page, with the numbers taken from stats.json (safe to rerun)."""
import json, re
st = json.load(open("../site/aegerital/data/stats.json")); s = open("section.html", encoding="utf8").read()
n = lambda v: f"{v:,}"
for k, v in dict(TREES=n(st["trees"]), CON=n(st["conifers"]), TALL=round(st["tallest"]), ORCH=st["orchards"], ZONE=st["zone_ha"], GRASS=round(st["grass_ha"]), FOUND=st["found_pct"], OFFICIAL=n(st["official"]), LOW=st["low"], HIGH=st["high"]).items():
    s = s.replace(f"@{k}@", str(v))
assert "@" not in s
p = "../site/index.html"; h = open(p, encoding="utf8").read()
h = re.sub(r'  <section class="project" id="aegerital"[^>]*>.*?</section>\n\n', "", h, flags=re.S)
# the Ägerital section is the last project, just before the marker
s = s.replace('<section class="project" id="aegerital">', '<section class="project" id="aegerital" style="border-top:1px solid var(--line);margin-top:40px">', 1)
assert h.count("  <!-- /projects -->") == 1
h = h.replace("  <!-- /projects -->", s + "  <!-- /projects -->", 1)
open(p, "w", encoding="utf8", newline="\n").write(h); print("section written", len(s))
