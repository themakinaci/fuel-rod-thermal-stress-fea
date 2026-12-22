# Mechanical betigi (Ansys icinde kosar). Ag, sinir kosullari, cozum, dugum verisi ve goruntuler.
# Ham cikti: is/cikti/<ad>/sonuc.txt ; ag: is/cikti/ag_<geometri>.txt
import os, shutil, math, time, traceback
from Ansys.Mechanical.DataModel.Enums import *
from Ansys.ACT.Automation.Mechanical import *
KOK = os.environ["YAKIT_KOK"]; IS = os.environ["YAKIT_IS"]
CIK = os.path.join(KOK, "is", "cikti")
LG = open(os.path.join(KOK, "log", "mech_" + IS + ".log"), "w")
def log(s):
    LG.write(time.strftime("%H:%M:%S ") + str(s) if str(s) not in ("BITTI", "HATA") else str(s)); LG.write("\n"); LG.flush()
def Q(v, b): return Quantity("%.10g [%s]" % (v, b))
QV = lambda q: q / (math.pi * 16.0)              # kW/m -> W/mm3  (R = 4 mm: q*1000 W/m /1000 mm / (pi R^2))
M = ExtAPI.DataModel.Project.Model
CAT = DataModelObjectCategory
B = {}

def sec(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities); s.Ids = ids; return s
def kenar(x=None, y=None):
    """Orta noktasi verilen x ya da y (mm) uzerinde olan kenarlar."""
    r = []
    for b in B.values():
        for e in b.GetGeoBody().Edges:
            c = [v * 1000 for v in e.Centroid]
            if (x is None or abs(c[0] - x) < 1e-4) and (y is None or abs(c[1] - y) < 1e-4) and e.Id not in r: r.append(e.Id)
    if not r: raise Exception("kenar yok x=%s y=%s" % (x, y))
    return r

BOY = {}
def ag(H, nr, ny):
    """Ilk cagride kontroller kurulur, sonrakilerde yalniz bolme sayisi degisir. Hicbir nesne silinmez."""
    if not BOY:
        M.Mesh.ElementOrder = ElementOrder.Quadratic
        dik, yat = [], {}
        for ad, b in B.items():
            f = M.Mesh.AddFaceMeshing(); f.Location = sec([x.Id for x in b.GetGeoBody().Faces])
            for e in b.GetGeoBody().Edges:
                c = [v * 1000 for v in e.Centroid]
                if abs(c[1] - H / 2.0) < 1e-4: dik.append(e.Id)
                else: yat.setdefault(ad, []).append(e.Id)
        yat["dikey"] = list(set(dik))
        for a in yat:
            z = M.Mesh.AddSizing(); z.Location = sec(yat[a]); z.Type = SizingType.NumberOfDivisions; BOY[a] = z
    for a, z in BOY.items():
        z.NumberOfDivisions = ny if a == "dikey" else nr[a]; z.Behavior = SizingBehavior.Hard
    M.Mesh.GenerateMesh()
    log("ag: %d dugum, %d eleman, durum %s" % (M.Mesh.Nodes, M.Mesh.Elements, M.Mesh.ObjectState))

def ag_yaz(ad):
    md = ExtAPI.DataModel.MeshDataByName("Global"); log("ag birimi: %s" % md.Unit)
    c = {"m": 1000.0, "mm": 1.0, "Meter": 1000.0, "Millimeter": 1.0}[str(md.Unit)]
    f = open(os.path.join(CIK, "ag_" + ad + ".txt"), "w")
    for n in md.Nodes: f.write("D %d %.10g %.10g\n" % (n.Id, n.X * c, n.Y * c))
    for a, b in B.items():
        for i in md.MeshRegionById(b.GetGeoBody().Id).ElementIds:
            f.write("E %d %s %s\n" % (i, a, " ".join([str(k) for k in md.ElementById(i).NodeIds])))
    f.close()

BAS = """/post1
/graphics,full
allsel
*get,NMX,node,0,num,maxd
*dim,NID,array,NMX
*dim,MSK,array,NMX
*dim,KOX,array,NMX
*dim,KOY,array,NMX
%s
*vfill,NID(1),ramp,1,1
*vget,MSK(1),node,1,nsel
*vget,KOX(1),node,1,loc,x
*vget,KOY(1),node,1,loc,y
*cfopen,sonuc,txt
*do,II,1,%d
set,II,last
%s
*vmask,MSK(1)
*vwrite,II,NID(1),KOX(1),KOY(1),%s
(F6.0,F10.0,%d(1X,E18.10))
*enddo
*cfclos
"""
def dokum(n, kalem):
    """kalem: [(dizi, '*vget kalemi')]"""
    return BAS % ("\n".join(["*dim,%s,array,NMX" % a for a, k in kalem]), n,
                  "\n".join(["*vget,%s(1),node,1,%s" % (a, k) for a, k in kalem]), ",".join([a + "(1)" for a, k in kalem]), 2 + len(kalem))
ISIL = [("DTE", "temp"), ("DTF", "tf,x")]
YAPI = [("DTE", "bfe,temp"), ("DSX", "s,x"), ("DSY", "s,y"), ("DSZ", "s,z"), ("DUX", "u,x"), ("DUY", "u,y")]

def ayarla(a, n):
    s = a.AnalysisSettings
    s.NumberOfSteps = n
    s.SolverUnits = SolverUnitsControlType.Manual; s.SolverUnitSystem = WBUnitSystemType.ConsistentNMM
def tablo(alan, t, v, b):
    if len(t) == 1: alan.Output.DiscreteValues = [Q(v[0], b)]
    else:
        alan.Inputs[0].DiscreteValues = [Quantity("%d [s]" % x) for x in t]
        alan.Output.DiscreteValues = [Q(x, b) for x in v]
def coz(a, ad):
    for d in ("sonuc.txt", "ds.dat", "solve.out"):      # onceki cozumun dosyasi yanlislikla okunmasin
        y = os.path.join(a.WorkingDir, d)
        if os.path.isfile(y): os.remove(y)
    a.Solve(True)
    log("%s: cozum durumu %s" % (ad, a.Solution.Status))
    if str(a.Solution.Status) != "Done":
        for i in ExtAPI.Application.Messages: log("ILETI %s: %s" % (i.Severity, i.DisplayString))
        for c in list(M.Geometry.GetChildren(CAT.Body, True)) + list(a.Children): log("%s durum %s" % (c.Name, c.ObjectState))
        raise Exception("cozum tamamlanmadi: " + ad)
    h = os.path.join(CIK, ad)
    if not os.path.isdir(h): os.makedirs(h)
    for d in ("sonuc.txt", "ds.dat", "solve.out"):
        shutil.copy(os.path.join(a.WorkingDir, d), os.path.join(h, d))

KUR = {}
def isil(ad, q, dis=None, komut=None, anahtar=None):
    """q: kW/m listesi. dis: pelet dis yuzey sicakligi listesi (C); verilmezse kilif disinda tasinim.
    Ayni anahtarla cagrilinca var olan analiz yeni degerlerle yeniden cozulur (analiz silinmez)."""
    n = len(q); t = [1] if n == 1 else range(0, n + 1); anahtar = anahtar or ad
    if anahtar not in KUR:
        a = M.Analyses[0] if not KUR else M.AddSteadyStateThermalAnalysis()
        a.Name = "Isi " + anahtar; ayarla(a, n)
        g = a.AddInternalHeatGeneration(); g.Location = sec([B["pelet"].GetGeoBody().Id])
        if dis: bc = a.AddTemperature(); bc.Location = sec(kenar(x=4.0))
        else:
            bc = a.AddConvection(); bc.Location = sec(kenar(x=4.694))
            bc.FilmCoefficient.Output.DiscreteValues = [Q(34000.0, "W m^-1 m^-1 K^-1")]
            bc.AmbientTemperature.Output.DiscreteValues = [Q(300.0, "C")]
        # Varsayilan isi yakinsama olcutu tasinim yukune gore olceklenir ve cok gevsektir (3. asamada merkez 4.6 C dusuk kalmisti).
        c = a.AddCommandSnippet(); c.StepSelectionMode = SequenceSelectionType.All
        c.Input = "cnvtol,heat,,1.0e-7,,1.0e-3\nneqit,50\n"
        for i, k in enumerate(komut or []):
            c = a.AddCommandSnippet(); c.Input = k; c.StepSelectionMode = SequenceSelectionType.ByNumber; c.StepNumber = i + 1
        a.Solution.AddCommandSnippet().Input = dokum(n, ISIL)
        r = a.Solution.AddTemperature(); r.Name = "Sicaklik"
        p = a.Solution.AddReactionProbe(); p.LocationMethod = LocationDefinitionMethod.BoundaryCondition; p.BoundaryConditionSelection = bc
        KUR[anahtar] = (a, g, bc, r, p)
    a, g, bc, r, p = KUR[anahtar]
    tablo(g.Magnitude, t, [QV(x) for x in (q if n == 1 else [0] + q)], "W mm^-1 mm^-1 mm^-1")
    if dis: tablo(bc.Magnitude, t, dis if n == 1 else [300.0] + dis, "C")
    coz(a, ad)
    a.Solution.EvaluateAllResults()
    log("ISI %s %s | sicaklik %s .. %s" % (ad, p.Heat, r.Minimum, r.Maximum))
    return a, r

def yapisal(ad, kaynak, n=1, anahtar=None):
    anahtar = "y_" + (anahtar or ad)
    if anahtar not in KUR:
        s = M.AddStaticStructuralAnalysis(); s.Name = "Yapi " + anahtar[2:]; ayarla(s, n)
        s.EnvironmentTemperature = Q(20.0, "C")
        d = s.AddDisplacement(); d.Location = sec(kenar(x=0.0)); d.XComponent.Output.DiscreteValues = [Q(0, "mm")]
        d = s.AddDisplacement(); d.Location = sec(kenar(y=0.0)); d.YComponent.Output.DiscreteValues = [Q(0, "mm")]
        im = None
        if n == 1:
            s.ImportLoad(kaynak)
            im = [k for c in s.Children for k in (c.Children or []) if k.Name.startswith("Imported Body Temp")][0]
            im.Location = sec([B["pelet"].GetGeoBody().Id])
        else:
            # Cok adimli aktarma tablosu betikle doldurulamadi (COM E_FAIL). Ag ve dugum numaralari ayni oldugu icin
            # her yuk adiminda sicaklik, isi cozumunun ayni adimindan LDREAD ile okunur; isle.py dugum dugum denetler.
            rth = os.path.join(KOK, "is", "isil_cok_adim"); shutil.copy(os.path.join(kaynak.WorkingDir, "file.rth"), rth + ".rth")
            for i in range(1, n + 1):
                c = s.AddCommandSnippet(); c.StepSelectionMode = SequenceSelectionType.ByNumber; c.StepNumber = i
                c.Input = "ldread,temp,%d,last,,,'%s','rth'\n" % (i, rth)
        s.Solution.AddCommandSnippet().Input = dokum(n, YAPI)
        r = s.Solution.AddNormalStress(); r.NormalOrientation = NormalOrientationType.ZAxis; r.Name = "Cevresel gerilme"
        KUR[anahtar] = (s, im, r)
    s, im, r = KUR[anahtar]
    if im: im.ImportLoad(); log("%s: aktarim %s" % (ad, im.ObjectState))
    coz(s, ad)
    s.Solution.EvaluateAllResults()
    log("%s: cevresel %s .. %s, ref %s" % (ad, r.Minimum, r.Maximum, s.EnvironmentTemperature))
    return s, r

def resim(nesne, dosya, uc=False):
    try:
        nesne.Activate()
        st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
        st.Width = 1920; st.Height = 1440; st.Background = GraphicsBackgroundType.White; st.CurrentGraphicsDisplay = False
        st.Resolution = GraphicsResolutionType.EnhancedResolution
        if uc: Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
        else: Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Front)
        Graphics.ViewOptions.ShowRuler = False
        Graphics.Camera.SetFit()
        Graphics.ExportImage(os.path.join(KOK, "gorsel", dosya), GraphicsImageExportFormat.PNG, st)
        log("goruntu " + dosya)
    except: log("GORUNTU ALINAMADI %s\n%s" % (dosya, traceback.format_exc()))

def yuzey(ad, adim=1):
    """Tam cubuk cozumunde Ansys'in buldugu pelet yuzey sicakligi (y = 0)."""
    for l in open(os.path.join(CIK, ad, "sonuc.txt")):
        w = l.split()
        if int(float(w[0])) == adim and abs(float(w[2]) - 4.0) < 1e-6 and abs(float(w[3])) < 1e-9: return float(w[4])
    raise Exception("yuzey sicakligi bulunamadi")
def malz(ad):
    B["pelet"].Material = ad; log("pelet malzemesi: " + B["pelet"].Material)

def P10():
    for asama, m in ((1, "UO2_k3_E200"), (2, "UO2_kT_E200")):
        malz(m)
        for n, e in ((10, "04"), (20, "02"), (40, "01")):
            ag(10.0, {"pelet": n}, n * 5 // 2)
            a, r = isil("asama%d_%s" % (asama, e), [20.0], [426.85], anahtar="pelet")
            if n == 40: ag_yaz("asama%d" % asama); resim(M.Mesh, "asama%d_ag.png" % asama); resim(r, "asama%d_sicaklik.png" % asama)

def C10():
    malz("UO2_kT_E200"); B["gaz"].Material = "Gaz_5700"; B["kilif"].Material = "Zirkonyum"
    ag(10.0, {"pelet": 40, "gaz": 3, "kilif": 6}, 100); ag_yaz("C10")
    a, r = isil("asama3", [20.0])
    resim(M.Mesh, "asama3_ag.png"); resim(r, "asama3_sicaklik.png")
    isil("asama3_6020", [6.020])
    isil("tarama_5a", [float(i) for i in range(1, 41)])
    sat = [x.split(",") for x in open(os.path.join(KOK, "veri", "guc_egrisi_aralik.csv")).read().split("\n")[1:] if x.strip()]
    for yd, ad in (("0.0", "tarama_5b_0"), ("0.3", "tarama_5b_03")):
        s = [x for x in sat if x[0] == yd]
        isil(ad, [float(x[1]) for x in s], komut=KGK(s))

def KGK(s):
    """Her yuk adimi icin gaz halkasinin iletkenligi; malzeme numarasi halkadaki elemandan alinir. nmm: mW/(mm K) = W/(m K)"""
    return ["nsel,s,loc,x,4.01,4.07\nesln,s,1\n*get,GE,elem,0,num,min\n*get,GM,elem,GE,attr,mat\nallsel\nmp,kxx,GM,%s\nmplist,GM,GM,1,kxx\n" % x[4] for x in s]

def P40():
    ag(40.0, {"pelet": 40}, 100); ag_yaz("P40"); resim(M.Mesh, "asama4a_4b_ag.png")
    t3, t6 = yuzey("asama3"), yuzey("asama3_6020"); log("3. asamadan yuzey sicakligi: %.4f, 6.020 kW/m: %.4f" % (t3, t6))
    for ad, m, q, ts in (("4a_1", "UO2_k3_E200", 20.0, 426.85), ("4a_2", "UO2_kT_E200", 20.0, 426.85), ("4a_3", "UO2_kT_E200", 20.0, t3),
                         ("4a_6020", "UO2_kT_E200", 6.020, t6), ("4b", "UO2_kT_ET", 20.0, t3)):
        malz(m)
        a, r = isil("isil_" + ad, [q], [ts], anahtar="pelet")
        s, g = yapisal("yapi_" + ad, a, anahtar="pelet")
        resim(g, "asama%s_cevresel.png" % ad)

def P5():
    ag(5.0, {"pelet": 40}, 50); ag_yaz("P5"); resim(M.Mesh, "asama4c_ag.png")
    t3 = yuzey("asama3"); log("3. asamadan yuzey sicakligi: %.4f" % t3)
    for ad, m in (("4c_Esabit", "UO2_kT_E200"), ("4c", "UO2_kT_ET")):
        malz(m)
        a, r = isil("isil_" + ad, [20.0], [t3], anahtar="pelet")
        s, g = yapisal("yapi_" + ad, a, anahtar="pelet")
        resim(g, "asama%s_cevresel.png" % ad)
    shutil.copy(os.path.join(s.WorkingDir, "file.rst"), os.path.join(KOK, "is", "4c.rst"))      # 3B gorunum icin
    n = 25
    a, r = isil("isil_6b", [float(i) for i in range(1, n + 1)], [yuzey("tarama_5a", i) for i in range(1, n + 1)])
    yapisal("yapi_6b", a, n)

try:
    if not os.path.isdir(CIK): os.makedirs(CIK)
    M.Geometry.Model2DBehavior = Model2DBehavior.AxiSymmetric
    log("2B davranis: %s" % M.Geometry.Model2DBehavior)
    for b in M.Geometry.GetChildren(CAT.Body, True): B[b.Name.split("\\")[-1]] = b
    log("govdeler: %s" % B.keys())
    {"P10": P10, "C10": C10, "P40": P40, "P5": P5}[IS]()
    log("BITTI")
except:
    log(traceback.format_exc()); log("HATA")
LG.close()
