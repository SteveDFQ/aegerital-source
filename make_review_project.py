"""Build the QGIS review project: aerial photo, all detected trees and the 100 points to check."""
import json, os, shutil
import numpy as np
from osgeo import gdal
from qgis.core import *
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QColor
gdal.UseExceptions()
app = QgsApplication([], False); app.initQgis()
HERE = os.path.abspath("provera"); GP = os.path.join(HERE, "provera.gpkg")
if os.path.exists(GP): raise SystemExit("provera.gpkg already exists: not overwriting a review")
ph = os.path.join(HERE, "snimak.tif")
if not os.path.exists(ph):
    gdal.Translate(ph, "work/ortho.tif", creationOptions=["COMPRESS=JPEG", "PHOTOMETRIC=YCBCR", "JPEG_QUALITY=88", "TILED=YES"])
    ds = gdal.Open(ph, gdal.GA_ReadOnly); gdal.SetConfigOption("COMPRESS_OVERVIEW", "JPEG"); gdal.SetConfigOption("PHOTOMETRIC_OVERVIEW", "YCBCR"); ds.BuildOverviews("AVERAGE", [2, 4, 8, 16, 32]); ds = None
crs = QgsCoordinateReferenceSystem("EPSG:2056")
def layer(name, fields, rows, first):
    m = QgsVectorLayer("Point?crs=EPSG:2056", name, "memory"); m.dataProvider().addAttributes([QgsField(n, t) for n, t in fields]); m.updateFields()
    fs = []
    for r in rows:
        f = QgsFeature(m.fields()); f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(r["x"], r["y"]))); f.setAttributes([r[n] for n, _ in fields]); fs.append(f)
    m.dataProvider().addFeatures(fs)
    o = QgsVectorFileWriter.SaveVectorOptions(); o.driverName = "GPKG"; o.layerName = name
    o.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteFile if first else QgsVectorFileWriter.CreateOrOverwriteLayer
    e = QgsVectorFileWriter.writeAsVectorFormatV3(m, GP, QgsCoordinateTransformContext(), o); assert e[0] == 0, e
    v = QgsVectorLayer(f"{GP}|layername={name}", name, "ogr"); assert v.isValid(); return v
rows = json.load(open("work/review.json"))
for i, r in enumerate(rows, 1): r["br"] = i; r["tree_id"] = r["id"]; r["napomena"] = ""
rev = layer("PROVERA", [("br", QVariant.Int), ("drvo", QVariant.Bool), ("razlog", QVariant.String), ("h", QVariant.Double), ("grupa", QVariant.String), ("napomena", QVariant.String), ("tree_id", QVariant.Int)], rows, True)
t = np.load("work/trees2.npz")
allr = [dict(x=float(x), y=float(y), h=round(float(h), 1), status=str(s)) for x, y, h, s in zip(t["x"], t["y"], t["h"], t["status"]) if s == "keep"]
al = layer("Sva pronadjena stabla", [("h", QVariant.Double), ("status", QVariant.String)], allr, False)
def ring(color, size, w): return QgsMarkerSymbol.createSimple({"name": "circle", "color": "0,0,0,0", "outline_color": color, "size": str(size), "size_unit": "MapUnit", "outline_width": str(w)})
rev.setRenderer(QgsCategorizedSymbolRenderer("drvo", [QgsRendererCategory(True, ring("255,225,0", 7, .7), "drvo"), QgsRendererCategory(False, ring("255,30,110", 7, .7), "nije drvo")]))
al.setRenderer(QgsSingleSymbolRenderer(ring("255,255,255,120", 4, .25)))
def lab(expr):
    s = QgsPalLayerSettings(); s.fieldName = expr; f = QgsTextFormat(); f.setSize(11); f.setColor(QColor("white")); b = QgsTextBufferSettings(); b.setEnabled(True); b.setSize(1); b.setColor(QColor("black")); f.setBuffer(b); s.setFormat(f); return QgsVectorLayerSimpleLabeling(s)
rev.setLabeling(lab("br")); rev.setLabelsEnabled(True)
ix = rev.fields().indexOf
rev.setEditorWidgetSetup(ix("drvo"), QgsEditorWidgetSetup("CheckBox", {}))
for f, a in (("br", "Broj"), ("drvo", "DA, ovo je drvo"), ("razlog", "Zašto je ovde"), ("h", "Visina (m)"), ("napomena", "Napomena (nije obavezno)")): rev.setFieldAlias(ix(f), a)
cf = rev.editFormConfig()
for f in ("br", "razlog", "h", "grupa", "tree_id", "fid"):
    if ix(f) >= 0: cf.setReadOnly(ix(f), True)
rev.setEditFormConfig(cf)
for f in ("fid", "tree_id", "grupa"): rev.setEditorWidgetSetup(ix(f), QgsEditorWidgetSetup("Hidden", {}))
rev.setDisplayExpression("\"br\" || '. ' || \"razlog\"")
c = rev.attributeTableConfig(); c.update(rev.fields()); c.setSortExpression('"br"'); rev.setAttributeTableConfig(c)
ra = QgsRasterLayer(ph, "Snimak 2025"); assert ra.isValid()
p = QgsProject.instance(); p.setCrs(crs); p.setTitle("Provera stabala")
for l in (ra, al, rev): p.addMapLayer(l)
f0 = rows[0]; p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(f0["x"] - 60, f0["y"] - 40, f0["x"] + 60, f0["y"] + 40), crs))
p.writeEntryBool("Paths", "/Absolute", False)
assert p.write(os.path.join(HERE, "Provera stabala.qgz"))
s = QgsMapSettings(); s.setLayers([rev, al, ra]); s.setDestinationCrs(crs); s.setExtent(QgsRectangle(f0["x"] - 90, f0["y"] - 60, f0["x"] + 90, f0["y"] + 60))
from qgis.PyQt.QtCore import QSize
s.setOutputSize(QSize(1200, 800)); j = QgsMapRendererParallelJob(s); j.start(); j.waitForFinished(); j.renderedImage().save("work/qgis_test.png")
print("ok", rev.featureCount(), al.featureCount(), Qgis.QGIS_VERSION, flush=True); os._exit(0)
