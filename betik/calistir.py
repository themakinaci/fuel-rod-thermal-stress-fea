"""Ansys kosulari. python betik/calistir.py [geo P10 C10 P40 P5]; verilmezse hepsi.
Isler sirayla kosar: ogrenci lisansinin cekirdek hakki acik duran ikinci bir Mechanical'e yetmiyor (HPC lisans hatasi).
P40 ve P5, C10'un buldugu yuzey sicakligini kullanir."""
import os, sys
import ayar

def is_kos(a):
    if a == "geo": return ayar.spaceclaim("geometri.py", "geometri.log")
    y = f"{ayar.LOG}/mech_{a}.log"
    if os.path.exists(y): os.remove(y)
    ok = ayar.workbench("proje.wbjn", f"wb_{a}.log", {"YAKIT_IS": a})
    son = open(y, encoding="utf-8", errors="replace").read().strip().splitlines()[-1]
    print(a, "Mechanical:", son, flush=True); return ok and son == "BITTI"

if __name__ == "__main__":
    for a in ("geo", "P10", "C10", "P40", "P5"):
        if a in (sys.argv[1:] or ("geo", "P10", "C10", "P40", "P5")) and not is_kos(a): sys.exit("kosu basarisiz: " + a)
