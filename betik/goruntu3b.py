"""3B dondurulmus gorunum (270 derece, dortte biri acik): MAPDL, Mechanical'in kendi sonuc dosyasini okuyup cizer; yeniden cozum yapilmaz."""
import glob, os, shutil, subprocess, sys
import ayar
EXE = os.path.join(ayar.ANSYS, "ansys", "bin", "winx64", "ANSYS261.exe")
def ciz(ad, kaynak, uzanti, komut, baslik):
    d = os.path.join(ayar.IS, "3b_" + ad); os.makedirs(d, exist_ok=True)
    for y in glob.glob(os.path.join(d, "*")): os.remove(y)
    shutil.copy(kaynak, os.path.join(d, "kaynak." + uzanti))
    open(os.path.join(d, "ciz.inp"), "w").write(f"""/post1
file,kaynak,{uzanti}
set,1,last
/show,png,rev
pngr,comp,1,-1
/gfile,1600
/title,{baslik}
/plopts,date,0
/plopts,logo,0
/triad,off
/expand,27,axis,,,10
/view,1,1,0.7,1
/graphics,power
/contour,1,9
/edge,1,1
{komut}
/show,close
finish
""")
    try: subprocess.run([EXE, "-b", "-smp", "-np", "2", "-j", "ciz", "-i", "ciz.inp", "-o", "ciz.out"], cwd=d, timeout=150)
    except subprocess.TimeoutExpired: print(ad, "sure siniri doldu, surec kapatildi"); return False
    p = sorted(glob.glob(os.path.join(d, "*.png")))
    shutil.copy(os.path.join(d, "ciz.out"), os.path.join(ayar.LOG, f"goruntu3b_{ad}.out"))
    if p: shutil.copy(p[-1], os.path.join(ayar.GORSEL, f"{ad}_3b.png"))
    print(ad, [os.path.basename(x) for x in p]); return bool(p)
if __name__ == "__main__":
    ok = ciz("asama3_sicaklik", os.path.join(ayar.IS, "C10_files", "dp0", "SYS", "MECH", "file.rth"), "rth", "plnsol,temp", "3. asama sicaklik (C) 20 kW/m")
    ok &= ciz("asama4c_cevresel", os.path.join(ayar.IS, "4c.rst"), "rst", "plnsol,s,z", "4c cevresel gerilme (MPa) 20 kW/m")
    sys.exit(not ok)
