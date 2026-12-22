# Mechanical betigi: 3B denetim modelleri (I3B: tam cubuk isi, G3B: pelet isi + gerilme). Ortak islevler mech.py'den alinir.
# Ham cikti: is/3b/cikti/<ad>/sonuc.txt: adim, dugum, r, aci, y ve sonuclar (yalniz kose dugumleri; Y eksenli silindirik koordinat).
import os
exec(open(os.path.join(os.environ["YAKIT_KOK"], "betik", "mech.py")).read().split("\ntry:\n    if not os.path.isdir(CIK)")[0])
CIK2 = CIK                                   # 2B modelin ciktilari (3. asamanin yuzey sicakligi icin)
CIK = os.path.join(KOK, "is", "3b", "cikti")
DOK = """/post1
/graphics,full
allsel
local,11,1,0,0,0,0,-90,0
csys,11
nsle,s,corner
*get,NMX,node,0,num,maxd
*dim,NID,array,NMX
*dim,MSK,array,NMX
*dim,KOX,array,NMX
*dim,KOY,array,NMX
*dim,KOZ,array,NMX
%s
*vfill,NID(1),ramp,1,1
*vget,MSK(1),node,1,nsel
*vget,KOX(1),node,1,loc,x
*vget,KOY(1),node,1,loc,y
*vget,KOZ(1),node,1,loc,z
*cfopen,sonuc,txt
set,last
rsys,11
%s
*vmask,MSK(1)
*vwrite,NID(1),KOX(1),KOY(1),KOZ(1),%s
(F10.0,%d(1X,E18.10))
*cfclos
"""
def dokum3(kalem):
    return DOK % ("\n".join(["*dim,%s,array,NMX" % a for a, k in kalem]), "\n".join(["*vget,%s(1),node,1,%s" % x for x in kalem]),
                  ",".join([a + "(1)" for a, k in kalem]), 3 + len(kalem))
R = lambda v: math.hypot(v.X, v.Z) * 1000
def yuz(kosul):
    """Butun koseleri kosulu saglayan yuzler."""
    r = set()
    for b in B.values():
        for f in b.GetGeoBody().Faces:
            if all([kosul(v) for v in f.Vertices]): r.add(f.Id)
    if not r: raise Exception("yuz yok")
    return list(r)
def ag3(nc, nr, ny):
    """nc: 45 derecelik yayda ve cekirdek kenarinda bolme, nr: {en buyuk yaricap: bolme}, ny: dikey bolme"""
    M.Mesh.ElementOrder = ElementOrder.Quadratic
    G = {}
    for b in B.values():
        for e in b.GetGeoBody().Edges:
            v = list(e.Vertices); a, c = sorted([R(v[0]), R(v[1])])
            if abs(v[0].Y - v[1].Y) > 1e-7: k = "dikey"
            elif c < 2.21 or c - a < 1e-5: k = "cevre"
            else: k = min(nr, key=lambda x: abs(x - c))
            G.setdefault(k, set()).add(e.Id)
    m = M.Mesh.AddAutomaticMethod(); m.Location = sec([b.GetGeoBody().Id for b in B.values()]); m.Method = MethodType.Sweep
    f = M.Mesh.AddFaceMeshing(); f.Location = sec(yuz(lambda v: abs(v.Y - YUST) < 1e-7) + yuz(lambda v: abs(v.Y) < 1e-7))
    for k in G:
        z = M.Mesh.AddSizing(); z.Location = sec(list(G[k])); z.Type = SizingType.NumberOfDivisions
        z.NumberOfDivisions = nc if k == "cevre" else ny if k == "dikey" else nr[k]; z.Behavior = SizingBehavior.Hard
        log("bolme %s: %d kenar, %d" % (k, len(G[k]), z.NumberOfDivisions))
    M.Mesh.GenerateMesh()
    md = ExtAPI.DataModel.MeshDataByName("Global"); t = {}
    for i in md.ElementIds: a = str(md.ElementById(i).Type); t[a] = t.get(a, 0) + 1
    log("AG %d dugum %d eleman, turler %s, durum %s" % (M.Mesh.Nodes, M.Mesh.Elements, t, M.Mesh.ObjectState))
    if M.Mesh.Nodes + M.Mesh.Elements >= 100000: raise Exception("ag siniri asildi")
YUST = 0.010
def isil3(ad, dis=None):
    a = M.Analyses[0]; a.Name = "Isi 3B"; ayarla(a, 1)
    g = a.AddInternalHeatGeneration(); g.Location = sec([b.GetGeoBody().Id for k, b in B.items() if k.startswith("pelet")]); tablo(g.Magnitude, [1], [QV(20.0)], "W mm^-1 mm^-1 mm^-1")
    if dis is None:
        bc = a.AddConvection(); bc.Location = sec(yuz(lambda v: abs(R(v) - 4.694) < 1e-4))
        bc.FilmCoefficient.Output.DiscreteValues = [Q(34000.0, "W m^-1 m^-1 K^-1")]
        bc.AmbientTemperature.Output.DiscreteValues = [Q(300.0, "C")]
    else: bc = a.AddTemperature(); bc.Location = sec(yuz(lambda v: abs(R(v) - 4.0) < 1e-4)); tablo(bc.Magnitude, [1], [dis], "C")
    a.AddCommandSnippet().Input = "cnvtol,heat,,1.0e-7,,1.0e-3\nneqit,50\n"
    a.Solution.AddCommandSnippet().Input = dokum3([("DTE", "temp")])
    r = a.Solution.AddTemperature(); r.Name = "Sicaklik"
    p = a.Solution.AddReactionProbe(); p.LocationMethod = LocationDefinitionMethod.BoundaryCondition; p.BoundaryConditionSelection = bc
    coz(a, ad); a.Solution.EvaluateAllResults()
    log("ISI %s | sicaklik %s .. %s" % (p.Heat, r.Minimum, r.Maximum)); return a
def yapisal3(kaynak):
    s = M.AddStaticStructuralAnalysis(); s.Name = "Gerilme 3B"; ayarla(s, 1); s.EnvironmentTemperature = Q(20.0, "C")
    e = 1e-7
    for ad, yz, bil in (("orta duzlem", yuz(lambda v: abs(v.Y - 0.005) < e), "YComponent"),
                        ("kesit x=0", yuz(lambda v: abs(v.X) < e and v.Z > -e), "XComponent"),
                        ("kesit z=0", yuz(lambda v: abs(v.Z) < e and v.X > -e), "ZComponent")):
        d = s.AddDisplacement(); d.Name = ad; d.Location = sec(yz); getattr(d, bil).Output.DiscreteValues = [Q(0, "mm")]; log("%s: %d yuz" % (ad, len(yz)))
    s.ImportLoad(kaynak)
    im = [k for c in s.Children for k in (c.Children or []) if k.Name.startswith("Imported Body Temp")][0]
    im.Location = sec([b.GetGeoBody().Id for b in B.values()]); im.ImportLoad(); log("aktarim %s" % im.ObjectState)
    cs = M.CoordinateSystems.AddCoordinateSystem(); cs.Name = "Silindirik (Y eksenli)"
    cs.CoordinateSystemType = CoordinateSystemTypeEnum.Cylindrical
    cs.OriginDefineBy = CoordinateSystemAlignmentType.Fixed; cs.OriginX = Q(0, "mm"); cs.OriginY = Q(0, "mm"); cs.OriginZ = Q(0, "mm")
    cs.PrimaryAxis = CoordinateSystemAxisType.PositiveZAxis; cs.PrimaryAxisDefineBy = CoordinateSystemAlignmentType.GlobalY
    cs.SecondaryAxis = CoordinateSystemAxisType.PositiveXAxis; cs.SecondaryAxisDefineBy = CoordinateSystemAlignmentType.GlobalX
    log("silindirik eksenler X=%s Y=%s Z=%s" % (list(cs.XAxis), list(cs.YAxis), list(cs.ZAxis)))
    s.Solution.AddCommandSnippet().Input = dokum3([("DTE", "bfe,temp"), ("DSX", "s,x"), ("DSY", "s,y"), ("DSZ", "s,z"), ("DUX", "u,x"), ("DUZ", "u,z")])
    r = s.Solution.AddNormalStress(); r.Name = "Cevresel gerilme"; r.CoordinateSystem = cs; r.NormalOrientation = NormalOrientationType.YAxis
    try: r.AverageAcrossBodies = True          # pelet bloklari tek malzeme, dugumleri ortak
    except: log("AverageAcrossBodies: " + traceback.format_exc())
    coz(s, "gerilme"); s.Solution.EvaluateAllResults()
    log("GERILME %s .. %s, ref %s" % (r.Minimum, r.Maximum, s.EnvironmentTemperature))
try:
    if not os.path.isdir(CIK): os.makedirs(CIK)
    for b in M.Geometry.GetChildren(CAT.Body, True): B[b.Name.split("\\")[-1]] = b
    log("%d govde: %s" % (len(B), sorted(B.keys()))); log("temas sayisi: %d" % len(M.Connections.GetChildren(CAT.ContactRegion, True)) if M.Connections else "temas yok")
    for k, b in B.items(): b.Material = {"pelet": "UO2_kT_ET", "gaz": "Gaz_5700", "kilif": "Zirkonyum"}[k.split("_")[0]]
    if IS == "I3B":
        ag3(8, {4.0: 9, 4.084: 2, 4.694: 4}, 19); isil3("isi_cubuk")
    else:
        ag3(8, {4.0: 10}, 13)
        t = CIK; CIK = CIK2; ts = yuzey("asama3"); CIK = t; log("3. asamadan yuzey sicakligi %.6f" % ts)
        yapisal3(isil3("isi_pelet", ts))
    log("BITTI")
except:
    log(traceback.format_exc()); log("HATA")
LG.close()
