# -*- coding: utf-8 -*-
# SpaceClaim betigi: dort geometriyi uretir. Koku YAKIT_KOK ortam degiskeninden alir.
import os, traceback
KOK = os.environ["YAKIT_KOK"]
L = open(os.path.join(KOK, "log", "geometri.log"), "w")
def log(s):
    L.write(str(s) + "\n"); L.flush()

def dortgen(part, ad, x0, x1, y1):
    P = lambda x, y: Point.Create(MM(x), MM(y), MM(0))
    k = [P(x0, 0), P(x1, 0), P(x1, y1), P(x0, y1)]
    c = List[ITrimmedCurve]()
    for i in range(4):
        c.Add(CurveSegment.Create(k[i], k[(i + 1) % 4]))
    return DesignBody.Create(part, ad, Body.CreatePlanarBody(Plane.PlaneXY, c))

try:
    from System.Collections.Generic import List
    isler = {"P10": (10, 1), "P40": (40, 1), "P5": (5, 1), "C10": (10, 3)}
    B = [("pelet", 0, 4.0), ("gaz", 4.0, 4.084), ("kilif", 4.084, 4.694)]
    for ad in ("P10", "P40", "P5", "C10"):
        H, n = isler[ad]
        DocumentHelper.CreateNewDocument()
        part = GetRootPart()
        for b, a0, a1 in B[:n]:
            dortgen(part, b, a0, a1, H)
        if n > 1:
            tur = type(part.ShareTopology)
            log("ShareTopology turu %s: %s" % (tur, [x for x in dir(tur) if x[0].isupper()]))
            part.ShareTopology = tur.Share
            log("ShareTopology sonra: %s" % part.ShareTopology)
        for b in part.Bodies:
            log("%s %s alan=%s m2" % (ad, b.GetName(), b.Shape.SurfaceArea))
        y = os.path.join(KOK, "is", "geo", ad + ".scdocx")
        DocumentSave.Execute(y)
        log("kaydedildi %s %s" % (y, os.path.exists(y)))
    log("BITTI")
except:
    log(traceback.format_exc())
    log("HATA")
L.close()
