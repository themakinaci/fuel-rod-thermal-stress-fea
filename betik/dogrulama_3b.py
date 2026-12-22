"""3B denetim: is/3b/cikti icindeki 3B sonuclari sonuc/ klasorundeki 2B Ansys sonuclariyla karsilastirir, 3B modelin girdisini ds.dat'tan denetler.
Cikti: sonuc/dogrulama_3b.csv ve sonuclar.md icin is/3b/denetim.md."""
import csv, os, re, sys
import numpy as np
import ayar
C3 = os.path.join(ayar.IS, "3b", "cikti"); S = lambda a: os.path.join(ayar.SONUC, a)
def oku(ad): return np.loadtxt(os.path.join(C3, ad, "sonuc.txt")).T
def csvoku(ad): return {k: np.array([float(r[k]) for r in D]) for D in [list(csv.DictReader(open(S(ad), encoding="utf-8")))] for k in D[0]}
def log(a): return open(os.path.join(ayar.LOG, a), encoding="utf-8", errors="replace").read()
hata = []
def girdi(ad, k, E=None):
    """k: {malzeme: (beklenen tablo, govde sayisi)}. Her malzeme numarasinin tablosu CSV ile ayni olmali."""
    ds = open(os.path.join(C3, ad, "ds.dat"), errors="replace").read(); so = open(os.path.join(C3, ad, "solve.out"), errors="replace").read()
    def tab(o):
        t = {}
        for m, v in re.findall(rf"^MP,{o},(\d+),([\d.eE+-]+)", ds, re.M): t[m] = [float(v)]
        for m, l in re.findall(rf"^MPDATA,{o},(\d+), ?\d*,([^!\n]*)", ds, re.M): t.setdefault(m, []).extend(float(x) for x in l.split(",") if x.strip())
        return t
    KX = tab("KXX") if E is None else tab("EX")
    say = {a: sum(len(v) == len(b) and np.allclose(v, b) for v in KX.values()) for a, (b, n) in k.items()}
    if any(say[a] not in (1, n) for a, (b, n) in k.items()) or sum(say.values()) != len(KX): hata.append(f"{ad}: malzeme tablolari {say}, toplam {len(KX)}")
    if E is not None:
        if any(v != [1e-5] for v in tab("ALPX").values()) or not tab("ALPX") or not all(np.allclose(v, 0.316) for v in tab("NUXY").values()): hata.append(f"{ad}: ALPX/NUXY")
        if not re.search(r"^tref,20\.?0*\b", ds, re.M | re.I): hata.append(f"{ad}: tref")
    elif "cnvtol,heat,,1.0e-7,,1.0e-3" not in ds: hata.append(f"{ad}: cnvtol yok")
    if re.search(r"\*\*\* ERROR", so): hata.append(f"{ad}: solve.out icinde ERROR")
    return say
V = lambda a, i=2: [float(l.split(",")[i]) for l in open(os.path.join(ayar.VERI, a), encoding="utf-8").read().splitlines()[1:] if l.strip()]
K = girdi("isi_cubuk", {"pelet": (V("uo2_iletkenlik.csv"), 9), "gaz": ([0.47384], 6), "kilif": (V("zirkonyum_iletkenlik.csv"), 6)})
girdi("isi_pelet", {"pelet": (V("uo2_iletkenlik.csv"), 18)}); girdi("gerilme", {"pelet": ([195.95e3, 167.52e3], 18)}, E=1)

n, r, a, y, T = oku("isi_cubuk"); p3 = csvoku("profil_asama3.csv"); T2 = lambda x: float(np.interp(x, p3["r_mm"], p3["T_C"]))
sat = []
def ekle(ad, u, v, tur=None, sinir=None):
    f = u - v; ok = None if sinir is None else (abs(f) < sinir if tur == "C" else abs(f / v) < sinir); sat.append((ad, u, v, f, ok))
    if ok is False: hata.append(f"{ad}: 3B {u:.4f}, 2B {v:.4f}")
hal = lambda rr, x: abs(rr - x) < 1e-4
W = {g: float(re.search(r"ISI (-?[\d.eE+-]+) \[W\]", log(f"mech_{g}.log")).group(1)) for g in ("I3B", "G3B")}
W2 = float(re.search(r"ISI asama3 (-?[\d.eE+-]+) \[W\]", log("mech_C10.log")).group(1))
ekle("merkez_sicaklik_C", T[r < 1e-6].mean(), T2(0), "C", 2)
ekle("pelet_yuzeyi_sicaklik_C", T[hal(r, 4)].mean(), T2(4.0), "C", 2)
ekle("kilif_ici_sicaklik_C", T[hal(r, 4.084)].mean(), T2(4.084), "C", 2)
ekle("kilif_disi_sicaklik_C", T[hal(r, 4.694)].mean(), T2(4.694), "C", 2)
ekle("disari_cikan_isi_W", abs(W["I3B"]), 0.75 * abs(W2), "%", 0.005)
ekle("pelet_modeli_disari_cikan_isi_W", abs(W["G3B"]), 0.75 * abs(W2), "%", 0.005)
enb = max(abs(T - T2(r)) for r, T in zip(r, T))
n, r, a, y, Tg, sr, st, sz, ur, uz = oku("gerilme"); p4 = csvoku("profil_asama4c.csv"); sek = csvoku("sekil_4c.csv")
o = abs(y - 5) < 1e-6; dis = o & hal(r, 4); eks = o & (r < 1e-6)
if not (o.any() and dis.any() and eks.any()): sys.exit("orta duzlem dugumu yok")
ekle("yuzey_cevresel_MPa", st[dis].mean(), p4["sigma_t"][-1], "%", 0.03)
ekle("yuzey_eksenel_MPa", sz[dis].mean(), p4["sigma_z"][-1], "%", 0.03)
ekle("merkez_cevresel_MPa", ((sr + st) / 2)[eks].mean(), p4["sigma_t"][0], "%", 0.03)
ekle("merkez_eksenel_MPa", sz[eks].mean(), p4["sigma_z"][0], "%", 0.03)
u2 = lambda h: sek["ur_um"][np.argmin(np.hypot(sek["r_mm"] - 4, sek["y_mm"] - h))]
ust = hal(r, 4) & (abs(y - 10) < 1e-6)
ekle("uc_disa_acilma_um", 1000 * (ur[ust].mean() - ur[dis].mean()), u2(5) - u2(0), "%", 0.03)
nT, rT, aT, yT, TT = oku("isi_pelet"); akt = np.max(np.abs(TT - Tg)) if np.array_equal(nT, n) else np.nan
if not akt < 0.01: hata.append(f"sicaklik aktarimi {akt}")
if hata: print("SORUN:", *hata, sep="\n  ")
with open(S("dogrulama_3b.csv"), "w", encoding="utf-8", newline="\n") as f:
    f.write("buyukluk,ansys_3b,ansys_2b,fark\n"); [f.write(f"{b},{u:.4f},{v:.4f},{d:.4f}\n") for b, u, v, d, k in sat]
AG = {g: re.search(r"AG (\d+) dugum (\d+) eleman", log(f"mech_{g}.log")).groups() for g in ("I3B", "G3B")}
t = "\n".join(f"| {b} | {u:.2f} | {v:.2f} | {d:+.3f} | {'tuttu' if k else 'TUTMADI'} |" for b, u, v, d, k in sat)
md = f"""## 3B denetim

2B eksenel simetrik sonuç, gerçek 3B modelle yeniden çözüldü: Y ekseni çevresinde 270 derece, 10 mm yükseklik. Isı modeli tam çubuktur (3. aşama, 20 kW/m), gerilme modeli tam boyda pelettir (4c). Malzeme, yük ve yakınsama ölçütü 2B ile aynıdır. {'Bütün denetimler tuttu.' if not hata else 'Tutmayan ya da sorunlu: ' + '; '.join(hata)}

| Büyüklük | 3B | 2B | Fark | Durum |
|---|---|---|---|---|
{t}

- Sınır: sıcaklıkta 2 °C, ısıda %0.5, gerilmede ve dışa açılmada %3. Isıda 2B değeri 200 W'ın 270/360 kadarıdır. Tablo `sonuc/dogrulama_3b.csv` içindedir.
- Tam çubukta köşe düğümlerinin hepsinde 2B profiliyle en büyük sıcaklık farkı {enb:.2f} °C'dir. Orta yükseklikte yüzey çevresel gerilmesi çevre boyunca {st[dis].min():.1f} ile {st[dis].max():.1f} MPa arasındadır.
- Isı modeli {AG['I3B'][0]} düğüm, {AG['I3B'][1]} eleman; gerilme modeli {AG['G3B'][0]} düğüm, {AG['G3B'][1]} eleman. Hepsi 20 düğümlü altı yüzlü. Isı ve gerilme aynı ağda çözüldü; aktarılan sıcaklıkta en büyük fark {akt:.4f} °C.
- Kesit, düzgün ağ için bloklara bölündü ve bloklar eksen boyunca uzatıldı; bu, 270 derece döndürmeyle aynı hacmi verir (hacimler betikte denetlendi). Bloklar ortak düğümlüdür. Kontur görüntülerinde blok sınırları ince çizgi olarak seçilebilir.
- Gerilme modelinde y = 5 mm düzleminde eksenel, iki kesit yüzeyinde yüzeye dik yer değiştirme sıfırdır. Çevresel gerilme Y eksenli silindirik sistemde okunur.
- Görüntüler (`gorsel/ansys_3b_*.png`, `gorsel/ansys_2b_*.png`) görünür Mechanical penceresinden `Graphics.ExportImage` ile alındı; logo Ansys'indir, sonradan eklenmedi. Zemin beyaz değil, Mechanical'in varsayılan açık gri zeminidir: beyaz zemin seçilince logo görüntüde çıkmıyor, logo rengi ise Ansys'in genel tercihidir ve değiştirilmedi. Ağ görüntüsündeki renk ölçeği eleman kalitesidir; gaz halkası 0.084 mm kalınlıkta olduğu için kalitesi düşüktür. 3B gerilme görüntüsünde silindirik sistemin oku modelin üstüne binmesin diye başlangıç noktası kendi ekseni boyunca görüntü dışına kaydırıldı; en küçük ve en büyük gerilme aynı kaldı. 2B görüntüler özgün projelerin kopyasından alındı.
"""
open(os.path.join(ayar.IS, "3b", "denetim.md"), "w", encoding="utf-8").write(md); print(md); sys.exit(bool(hata))
