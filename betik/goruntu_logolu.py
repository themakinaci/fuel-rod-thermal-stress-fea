"""Logolu goruntuler: Mechanical gorunur pencerede acilir. python betik/goruntu_logolu.py [I3B G3B C10 P5]
C10 ve P5 icin 2B projenin is/3b/kopya icindeki kopyasi kullanilir; yoksa olusturulur, ozgun projeye dokunulmaz."""
import os, shutil, sys
import ayar
PROJE = {"I3B": "is/3b/I3B.wbpj", "G3B": "is/3b/G3B.wbpj", "C10": "is/3b/kopya/C10.wbpj", "P5": "is/3b/kopya/P5.wbpj"}
def is_kos(a):
    h = os.path.join(ayar.KOK, PROJE[a])
    if "kopya" in h and not os.path.exists(h):
        shutil.copytree(f"{ayar.IS}/{a}_files", h[:-5] + "_files"); shutil.copy(f"{ayar.IS}/{a}.wbpj", h)
    y = f"{ayar.LOG}/gor_{a}.log"
    if os.path.exists(y): os.remove(y)
    ok = ayar.workbench("goruntu_3b.wbjn", f"wbgor_{a}.log", {"YAKIT_IS": a, "YAKIT_PROJE": PROJE[a], "YAKIT_MECH": "betik/goruntu_mech.py"}, 300)
    son = open(y, encoding="utf-8", errors="replace").read().strip().splitlines()[-1] if os.path.exists(y) else "log yok"
    print(a, "Mechanical:", son, flush=True); return ok and son == "BITTI"
if __name__ == "__main__":
    k = [a for a in sys.argv[1:] or PROJE if not is_kos(a)]
    if k: sys.exit("goruntu alinamadi: " + " ".join(k))
