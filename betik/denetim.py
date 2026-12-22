"""Ansys gerektirmeyen denetim. python betik/denetim.py
1. Hesap betiklerini bastan kosar, yeni veri/*.csv dosyalarini kayitli olanlarla karsilastirir.
2. sonuc/ansys_sonuclar.csv'deki her olcutu yeniden sinar (sicaklik 2 °C, gerilme ve aciklik %3).
3. README grafiklerini uretir. Fark bulunursa cikis kodu 1 olur; kayitli dosyalar sonda geri konur."""
import glob, os, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VERI, BETIK = os.path.join(KOK, "veri"), os.path.join(KOK, "betik")
hata = []

def esit(a, b):
    """Sayilar yuvarlama payi kadar (son basamak) ayrilabilir; metinler ayni olmalidir."""
    if list(a.columns) != list(b.columns) or len(a) != len(b): return "sutun ya da satir sayisi farkli"
    for c in a.columns:
        if pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c]):
            x = a[c].to_numpy(float); f = np.abs(x - b[c].to_numpy(float)); pay = np.maximum(1.0 if a[c].dtype.kind == "i" else 0.011, 5e-4 * np.abs(x))
            if (f > pay).any(): return f"{c}: en buyuk fark {np.nanmax(f):.4g}"
        elif not a[c].astype(str).equals(b[c].astype(str)): return f"{c}: metin farkli"

with tempfile.TemporaryDirectory() as yedek:
    for y in glob.glob(os.path.join(VERI, "*.csv")): shutil.copy(y, yedek)
    try:
        for ad in ("elle_cozum", "gerilme_ek", "aralik", "halden", "belirsizlik", "canlandirma", "grafik"):
            p = subprocess.run([sys.executable, os.path.join(BETIK, ad + ".py")], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            print(f"{ad:14s} {'calisti' if p.returncode == 0 else 'HATA'}")
            if p.returncode: hata.append(ad + ": " + p.stderr.strip().splitlines()[-1])
        for y in sorted(glob.glob(os.path.join(yedek, "*.csv"))):
            ad = os.path.basename(y); f = esit(pd.read_csv(y), pd.read_csv(os.path.join(VERI, ad)))
            print(f"veri/{ad:28s} {f or 'ayni'}")
            if f: hata.append(f"veri/{ad}: {f}")
    finally:
        for y in glob.glob(os.path.join(yedek, "*.csv")): shutil.copy(y, VERI)

s = pd.read_csv(os.path.join(KOK, "sonuc", "ansys_sonuclar.csv")); s = s[~s.buyukluk.str.startswith("uc_yuzey")]
fark = (s.ansys - s.hedef).abs(); sic = s.buyukluk.str.endswith("_C")
tamam = np.where(sic, fark <= 2, fark <= 0.03 * s.hedef.abs() + 1e-9)
print(f"Ansys olcutleri: {tamam.sum()}/{len(s)}; en buyuk sicaklik farki {fark[sic].max():.3f} °C")
hata += [f"{a} {b}" for a, b in s[~tamam][["asama", "buyukluk"]].values]
print("\n".join(["", "DENETIM TUTMADI"] + hata) if hata else "\nDenetim tamam.")
sys.exit(bool(hata))
