def sub(p, rs):
    s = open(p, encoding="utf8").read()
    for a, b in rs:
        assert s.count(a) == 1, (p, s.count(a), a[:70])
        s = s.replace(a, b)
    open(p, "w", encoding="utf8", newline="\n").write(s)

sub("build_relief.py", [("** .85; light", "** 1.15; light"), ("dark * 128", "dark * 104")])
sub("build_data.py", [
    ('cand = np.flatnonzero((X["kind"] <= 2)', 'brook = unary_union([g.buffer(14) for g in geo("waterway") + geo("water")])\nbank = np.array([brook.contains(Point(p)) for p in P])\ncand = np.flatnonzero(~bank & (X["kind"] <= 2)'),
])
sub("hero.sh", [("#17.9/47.1277/8.5785", "#17.8/47.1277/8.5806")])
sub("../site/aegerital/index.html", [("['Orchards', { center: [8.5722, 47.1277], zoom: 17.3", "['Orchards', { center: [8.5806, 47.1277], zoom: 17.5")])

SECTION = '''  <section class="project" id="aegerital">
    <div class="ph">
      <div>
        <div class="kicker">Project 03 · December 2026</div>
        <h2>Ägerital: from photo to map</h2>
      </div>
    </div>
    <div class="tags"><span>LiDAR</span><span>Feature detection</span><span>GL style specification</span><span>Symbolic 3D</span><span>Relief shading</span><span>Symbol design</span><span>swisstopo open data</span></div>

    <figure class="hero">
      <a href="aegerital/"><img src="img/ae_compare.jpg" alt="Aerial photo on the left and the drawn map of the same valley on the right, with a line to drag between them" loading="eager"></a>
      <figcaption>Drag the line and the photo becomes a map. Four square kilometres of the Ägeri valley, Switzerland.</figcaption>
    </figure>
    <div class="cta">
      <a class="btn primary" href="aegerital/">Compare photo and map →</a>
      <a class="btn" href="aegerital/?view=3d&amp;show=map#16.35/47.1262/8.5690/-52/67">See it in 3D</a>
      <a class="btn" href="aegerital/style.js" target="_blank">Style source</a>
    </div>

    <figure class="hero" style="margin-top:26px">
      <a href="aegerital/?view=3d&amp;show=map#16.35/47.1262/8.5690/-52/67"><img src="img/ae_3d.jpg" alt="3D view of pastures, farms, orchards and forest, with every tree as a small model" loading="lazy"></a>
      <figcaption>@TREES@ trees, each standing where the LiDAR found it, at its own height and crown width.</figcaption>
    </figure>
    <div class="grid2">
      <figure class="card"><a href="aegerital/?show=map#17.8/47.1277/8.5806"><img src="img/ae_close.jpg" alt="Close view of an orchard with tree symbols, farm buildings and a stream" loading="lazy"></a>
        <figcaption>Close up: orchard, broadleaf and conifer have their own symbols, all lit from the north-west like the relief.</figcaption></figure>
      <figure class="card"><a href="aegerital/?show=map#14.4/47.1308/8.5722"><img src="img/ae_sheet.jpg" alt="The whole map sheet with village, pastures and woods" loading="lazy"></a>
        <figcaption>Far out: the same symbols shrink into texture, and relief and names take over.</figcaption></figure>
      <figure class="card"><a href="aegerital/?view=3d&amp;show=map#17.1/47.1258/8.5607/-75/64"><img src="img/ae_forest.jpg" alt="Forest edge in 3D with conifers and broadleaf trees" loading="lazy"></a>
        <figcaption>The forest edge in 3D. Conifers and broadleaf trees are told apart by their colour in the April photo.</figcaption></figure>
      <figure class="card"><a href="aegerital/?show=map&amp;zone=1#16.6/47.1288/8.5808"><img src="img/ae_zone.jpg" alt="Hatched 10 m buffer along streams and hedges" loading="lazy"></a>
        <figcaption>One use for it: a 10 m buffer without fertiliser along streams, hedges and woods, @ZONE@ of @GRASS@ ha of grassland. The legal minimum in Switzerland is 3 m.</figcaption></figure>
    </div>

    <div class="cols">
      <div>
        <h3>Finding the trees</h3>
        <p>Subtracting the bare ground from the surface leaves the height of everything standing on it. Clear rules on height, size, shape and colour then decide what is a single tree, a hedge or a wood.
          There is no trained model, so every decision can be explained. As a check, the detection finds @FOUND@% of the @OFFICIAL@ single trees on the official Swiss map, within 4 m.</p>
        <h3>Drawing them</h3>
        <ul>
          <li>Symbols are sized in metres, not pixels, so a crown covers the same ground at every zoom.</li>
          <li>Grass and shadow colours start from the valley itself. Relief uses cool shadows and warm light, computed from the 0.5 m terrain model.</li>
          <li>In 3D the trees stay symbols: three simple shapes, stretched to each tree's measured height and width.</li>
          <li>Outside the sheet, MapTiler Planet continues the map in the same colours, only quieter.</li>
        </ul>
        <h3>How it was made</h3>
        <p>The detection idea comes from a pasture survey pipeline a friend built and let me reuse. I moved it to Swiss open data and turned its result into a map, working with an AI coding assistant. Looking at the output against the photo caught the mistakes:</p>
        <ul>
          <li>roofs and parked vehicles counted as trees, until official building outlines ruled them out;</li>
          <li>bare trees over green April grass passed for conifers, until crown brightness decided;</li>
          <li>trees on a stream bank were drawn as an orchard.</li>
        </ul>
      </div>
      <aside class="facts">
        <h3>Facts</h3>
        <dl>
          <dt>Area</dt><dd>2 × 2 km, @LOW@ to @HIGH@ m above sea level</dd>
          <dt>Trees</dt><dd>@TREES@, of which @CON@ conifers; the tallest is @TALL@ m</dd>
          <dt>Orchards</dt><dd>@ORCH@</dd>
          <dt>Tools</dt><dd>Python (SciPy, scikit-image, Shapely), GDAL, QGIS, MapLibre GL JS 6, three.js</dd>
        </dl>
        <h3>Data</h3>
        <dl>
          <dt>Photo</dt><dd>SWISSIMAGE 10 cm, 2025</dd>
          <dt>Heights</dt><dd>swissSURFACE3D 2024 and swissALTI3D 2026, 0.5 m</dd>
          <dt>Base layers</dt><dd>Buildings, roads, streams: swisstopo base map</dd>
          <dt>Around it</dt><dd>MapTiler Planet v4 and terrain-RGB v2</dd>
          <dt>Source</dt><dd>© swisstopo, © MapTiler, © OpenStreetMap contributors</dd>
        </dl>
      </aside>
    </div>
  </section>

'''
open("section.html", "w", encoding="utf8", newline="\n").write(SECTION)
