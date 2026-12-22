# Mechanical betigi (gorunur pencerede kosar): logolu goruntuler. YAKIT_IS: I3B, G3B (3B) ya da C10, P5 (2B kopyalar). Cozum degismez, proje kaydedilmez.
import os, time, traceback
from Ansys.Mechanical.DataModel.Enums import *
KOK = os.environ["YAKIT_KOK"]; IS = os.environ["YAKIT_IS"]
LG = open(os.path.join(KOK, "log", "gor_" + IS + ".log"), "w")
def log(s):
    LG.write(str(s) + "\n"); LG.flush()
M = ExtAPI.DataModel.Project.Model; V = Graphics.ViewOptions; RP = V.ResultPreference; ME = MechanicalEnums.Graphics
def bul(analiz, sonuc):
    a = [x for x in M.Analyses if x.Name == analiz]
    if len(a) != 1: raise Exception("analiz bulunamadi: %s, var olan %s" % (analiz, [x.Name for x in M.Analyses]))
    r = [x for x in a[0].Solution.Children if x.Name == sonuc][0]
    log("%s / %s: cozum %s, %s .. %s" % (analiz, sonuc, a[0].Solution.Status, r.Minimum, r.Maximum)); return r
def resim(nesne, dosya, yon, yakin, cizgi=False, en=2560, boy=1440):
    """Zemin: Mechanical'in varsayilan zemini. Beyaz zeminde (GraphicsBackgroundType.White) beyaz logo gorunmuyor; Ansys tercihleri degistirilmez."""
    M.Ambient = 0.5; M.Specular = 0.0          # yalniz bu modelin isigi; golgede kalan kesit de okunsun
    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.Width = en; st.Height = boy; st.Background = GraphicsBackgroundType.GraphicsAppearanceSetting; st.CurrentGraphicsDisplay = False
    st.Resolution = GraphicsResolutionType.EnhancedResolution; st.Capture = GraphicsCaptureType.ImageAndLegend
    y = os.path.join(KOK, "gorsel", dosya); c = Graphics.Camera
    for i in (1, 2):                           # ilk cizimde Min/Max etiketleri yerlesmemis olabiliyor
        nesne.Activate()
        V.ShowLogo = True; V.ShowLegend = True; V.ShowTriad = True; V.ShowRuler = True; V.ShowCoordinateSystems = False; V.ShowMesh = cizgi
        RP.ExtraModelDisplay = ME.ExtraModelDisplay.ShowElements if cizgi else ME.ExtraModelDisplay.NoWireframe
        # Gercek olcek yalniz gerilmede: sicaklik sonucunda bu ayar Min/Max etiketlerini siliyor (zaten bicim degisimi yok).
        if "cevresel" in dosya: RP.DeformationScaling = ME.DeformationScaling.True; RP.DeformationScaleMultiplier = 1
        RP.ShowMinimum = True; RP.ShowMaximum = True
        c.SetSpecificViewOrientation(yon); c.SetFit(); c.Zoom(yakin); Graphics.Redraw()
        if os.path.exists(y): os.remove(y)
        Graphics.ExportImage(y, GraphicsImageExportFormat.PNG, st)
    log("goruntu %s %s, olcek %s x %s" % (dosya, os.path.exists(y), RP.DeformationScaling, RP.DeformationScaleMultiplier))
try:
    log("toplu mod: %s" % ExtAPI.UserInterface.IsBatchMode)
    ExtAPI.Application.ActiveUnitSystem = MechanicalUnitSystem.StandardNMM        # C, MPa, mm
    ExtAPI.Application.ActiveMetricTemperatureUnit = MetricTemperatureUnitType.Celsius
    ISO, ON = ViewOrientationType.Iso, ViewOrientationType.Front
    if IS == "I3B":
        M.Mesh.DisplayStyle = MeshDisplayStyle.ElementQuality          # renk olcegi: eleman kalitesi
        resim(M.Mesh, "ansys_3b_ag.png", ISO, 1.08, True)
        resim(bul("Isi 3B", "Sicaklik"), "ansys_3b_sicaklik.png", ISO, 1.08)
    elif IS == "G3B":
        # Silindirik sistemin oku modelin ustune ciziliyor. Baslangic kendi ekseni boyunca kaydirilir: ayni eksen, ayni bilesenler; sonuc rst'den yeniden okunur.
        r = bul("Gerilme 3B", "Cevresel gerilme"); a = (r.Minimum.Value, r.Maximum.Value)
        r.CoordinateSystem.OriginY = Quantity("-1000 [mm]"); r.Parent.EvaluateAllResults(); b = (r.Minimum.Value, r.Maximum.Value)
        log("eksen kaydirma oncesi %s, sonrasi %s" % (a, b))
        if max([abs(x - y) for x, y in zip(a, b)]) > 1e-3: raise Exception("sonuc degisti")
        resim(bul("Gerilme 3B", "Cevresel gerilme"), "ansys_3b_cevresel.png", ISO, 1.08)
    elif IS == "C10": resim(bul("Isi asama3", "Sicaklik"), "ansys_2b_sicaklik.png", ON, 0.85)
    elif IS == "P5": resim(bul("Yapi pelet", "Cevresel gerilme"), "ansys_2b_cevresel.png", ON, 0.85)
    M.Activate(); log("BITTI")
except:
    log(traceback.format_exc()); log("HATA")
LG.close()
