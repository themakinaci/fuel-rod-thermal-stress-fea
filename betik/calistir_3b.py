"""3B denetim kosulari. python betik/calistir_3b.py [geo I3B G3B]; verilmezse hepsi, sirayla."""
import os, sys
import ayar
def is_kos(a):
    if a == "geo": return ayar.spaceclaim("geometri_3b.py", "geometri_3b.log")
    y = f"{ayar.LOG}/mech_{a}.log"
    if os.path.exists(y): os.remove(y)
    ok = ayar.workbench("proje_3b.wbjn", f"wb_{a}.log", {"YAKIT_IS": a})
    son = open(y, encoding="utf-8", errors="replace").read().strip().splitlines()[-1] if os.path.exists(y) else "log yok"
    print(a, "Mechanical:", son, flush=True); return ok and son == "BITTI"
if __name__ == "__main__":
    for a in sys.argv[1:] or ("geo", "I3B", "G3B"):
        if not is_kos(a): sys.exit("kosu basarisiz: " + a)
