# -*- coding: utf-8 -*-
# SpaceClaim betigi: 3B denetim modelleri (270 derece, eksen Y, bos ceyrek x>0 z>0). I3B: tam cubuk, G3B: yalniz pelet, orta yukseklikte bolunmus.
# Kesit, duzgun dortgen ag icin bloklara ayrilir: her ceyrekte ortada dortgen bir cekirdek, cevresinde iki blok. Bloklar ortak topolojilidir.
import os, math, traceback
KOK = os.environ["YAKIT_KOK"]
L = open(os.path.join(KOK, "log", "geometri_3b.log"), "w")
def log(s):
    L.write(str(s) + "\n"); L.flush()
A, C = 2.0, 1.55          # cekirdegin kosesi eksende 2.0 mm, kosegende (1.55, 1.55) mm

def N(r, aci, y):
    t = math.radians(aci); return Point.Create(MM(r * math.cos(t)), MM(y), MM(r * math.sin(t)))
def blok(part, ad, kose, y0, h):
    """kose: [(r, aci)]; art arda iki kose ayni yaricapta ve r >= 4 ise aralari yaydir."""
    c = List[ITrimmedCurve]()
    for i in range(len(kose)):
        a, b = kose[i], kose[(i + 1) % len(kose)]
        p, q = N(a[0], a[1], y0), N(b[0], b[1], y0)
        if abs(a[0] - b[0]) < 1e-9 and a[0] > 3.9:
            # +Y cevresinde donus, aci (x'ten z'ye) azalirken pozitiftir
            yon = Direction.DirY if b[1] < a[1] else -Direction.DirY
            c.Add(CurveSegment.CreateArc(Point.Create(0, MM(y0), 0), p, q, yon))
        else: c.Add(CurveSegment.Create(p, q))
    d = Plane.Create(Frame.Create(Point.Create(0, MM(y0), 0), Direction.DirZ, Direction.DirX))     # normal +Y
    return DesignBody.Create(part, ad, Body.ExtrudeProfile(Profile(d, c), MM(h)))
def kesit(part, y0, h, halka, ek=""):
    n = 0; k = C * math.sqrt(2)
    for f in (90, 180, 270):
        blok(part, "pelet_%s%dc" % (ek, f), [(0, f), (A, f), (k, f + 45), (A, f + 90)], y0, h)
        for j, (r0, r1) in enumerate((((A, f), (k, f + 45)), ((k, f + 45), (A, f + 90)))):
            blok(part, "pelet_%s%d%s" % (ek, f, "ab"[j]), [r0, (4.0, r0[1]), (4.0, r1[1]), r1], y0, h)
            for ad, a, b in halka:
                blok(part, "%s_%s%d%s" % (ad, ek, f, "ab"[j]), [(a, r0[1]), (b, r0[1]), (b, r1[1]), (a, r1[1])], y0, h)
try:
    from System.Collections.Generic import List
    for ad in ("I3B", "G3B"):
        DocumentHelper.CreateNewDocument(); part = GetRootPart()
        if ad == "I3B": kesit(part, 0, 10, [("gaz", 4.0, 4.084), ("kilif", 4.084, 4.694)])
        else: kesit(part, 0, 5, [], "alt"); kesit(part, 5, 5, [], "ust")
        part.ShareTopology = type(part.ShareTopology).Share
        v = {}
        for b in part.Bodies:
            k = b.GetName().split("_")[0]; v[k] = v.get(k, 0) + b.Shape.Volume * 1e9
        for k, (a, b) in {"pelet": (0, 4.0), "gaz": (4.0, 4.084), "kilif": (4.084, 4.694)}.items():
            if k in v:
                h = 0.75 * math.pi * (b * b - a * a) * 10
                log("%s %s hacim %.6f mm3, beklenen %.6f" % (ad, k, v[k], h))
                if abs(v[k] / h - 1) > 1e-6: raise Exception("hacim yanlis")
        y = os.path.join(KOK, "is", "3b", ad + ".scdocx"); DocumentSave.Execute(y)
        log("%s: %d govde, ortak topoloji %s, kaydedildi %s" % (ad, part.Bodies.Count, part.ShareTopology, os.path.exists(y)))
    log("BITTI")
except:
    log(traceback.format_exc()); log("HATA")
L.close()
