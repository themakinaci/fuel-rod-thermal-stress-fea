"""Ansys'in ham dugum ciktisini (is/cikti) sonuc/*.csv dosyalarina cevirir, hedeflerle karsilastirir ve
her cozumun dogru modelden geldigini ds.dat / solve.out uzerinden denetler. Ozet: is/ozet.json"""
import csv, json, os, re, sys
import numpy as np
import ayar
CIK = os.path.join(ayar.IS, "cikti"); R = 4.0; RO = 4.694
V = lambda *a: os.path.join(ayar.VERI, *a); S = lambda *a: os.path.join(ayar.SONUC, *a)
satir, sorun, denet, denge = [], [], [], []

def oku_csv(y):
    with open(y, encoding="utf-8") as f: return list(csv.DictReader(f))
def yaz_csv(y, bas, sat):
    with open(S(y), "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(bas); w.writerows(sat)
def hedef(dosya): return {(r["asama"], r["buyukluk"]): float(r["hedef"]) for r in oku_csv(V(dosya))}
def ekle(asama, ad, a, h=None, tur=None, sinir=None):
    """tur: 'C' (2 C), '%' (yuzde 3), None (kabul olcutune girmez)"""
    f = None if h is None else a - h; ok = None
    if tur == "C": ok = abs(f) < (sinir or 2)
    if tur == "%": ok = abs(f) < (sinir or 0.03) * abs(h)
    satir.append(dict(asama=asama, buyukluk=ad, ansys=a, hedef=h, fark=f, tur=tur, ok=ok))
    if ok is False: sorun.append(f"{asama} {ad}: {a:.4f}, hedef {h:.4f}")

class Ag:
    def __init__(s, ad):
        s.xy, s.el = {}, []
        for l in open(os.path.join(CIK, f"ag_{ad}.txt")):
            w = l.split()
            if w[0] == "D": s.xy[int(w[1])] = (float(w[2]), float(w[3]))
            else: s.el.append((int(w[1]), w[2], [int(x) for x in w[3:]]))
        s.no = np.array(sorted(s.xy)); s.x, s.y = np.array([s.xy[i] for i in s.no]).T
        s.sira = {n: i for i, n in enumerate(s.no)}; s.orta = {}
        for k, (i, b, n) in enumerate(s.el):
            p = np.array([s.xy[j] for j in n[:4]]); q = np.roll(p, -1, 0)
            if np.sum(p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]) < 0: n = [n[j] for j in (0, 3, 2, 1, 7, 6, 5, 4)]; s.el[k] = (i, b, n)
            for j in range(4):
                a, c, m = n[j], n[(j + 1) % 4], n[4 + j]; s.orta[m] = (a, c)
                assert np.allclose(s.xy[m], (np.array(s.xy[a]) + s.xy[c]) / 2, atol=1e-6), "kenar ortasi sirasi"
        s.kose = np.array([n not in s.orta for n in s.no])
    def yaz(s, ad):
        yaz_csv(f"ag_{ad}.csv", ["eleman", "bolge"] + [f"n{i}" for i in range(1, 9)], [[i, b, *n] for i, b, n in s.el])
        yaz_csv(f"ag_{ad}_dugum.csv", ["dugum", "r_mm", "y_mm"], [[n, f"{x:.6f}", f"{y:.6f}"] for n, x, y in zip(s.no, s.x, s.y)])

def coz(ad, ag, n=1):
    """(adim, dugum, deger) dizisi; dugum sirasi ag.no. Koordinatlar agdakiyle karsilastirilir."""
    d = np.loadtxt(os.path.join(CIK, ad, "sonuc.txt")); cik = []
    for i in range(1, n + 1):
        e = d[d[:, 0] == i]; ix = {int(k): j for j, k in enumerate(e[:, 1])}; e = e[[ix[k] for k in ag.no]]
        assert np.allclose(e[:, 2], ag.x, atol=1e-6) and np.allclose(e[:, 3], ag.y, atol=1e-6), ad + ": dugum koordinati tutmuyor"
        v = e[:, 4:].copy()
        if v.shape[1] == 6:           # gerilme kenar ortasi dugumlerinde kose ortalamasidir (Mechanical de boyle gosterir)
            for m, (a, b) in ag.orta.items(): v[ag.sira[m], 1:4] = (v[ag.sira[a], 1:4] + v[ag.sira[b], 1:4]) / 2
        cik.append(v)
    return np.array(cik)

def cizgi(ag, y=0.0, xm=99, kose=False):
    i = np.where((abs(ag.y - y) < 1e-6) & (ag.x < xm + 1e-6) & (ag.kose if kose else True))[0]; return i[np.argsort(ag.x[i])]
def hacim(ag, T):
    """2/R^2 int T r dr, y = 0; ikinci derece elemanda Simpson (r*T icin tam)."""
    i = cizgi(ag, xm=R); x, f = ag.x[i], T[i] * ag.x[i]; h = x[2::2] - x[:-2:2]
    return 2 / R**2 * np.sum(h / 6 * (f[:-2:2] + 4 * f[1:-1:2] + f[2::2]))
def nokta(ag, x, y=0.0): return int(np.argmin(np.hypot(ag.x - x, ag.y - y)))
def tasinim(ag, T, H=10.0):
    """Kilif disindan suya gecen isi (W): 2 pi R h int (T - 300) dy."""
    i = np.where(abs(ag.x - RO) < 1e-6)[0]; i = i[np.argsort(ag.y[i])]; f = T[i] - 300; h = np.diff(ag.y[i][::2])
    return 2 * np.pi * RO * 1e-3 * 34000 * np.sum(h / 6 * (f[:-2:2] + 4 * f[1:-1:2] + f[2::2])) * 1e-3

def model(ad, *, k=None, E=None, q=None, dis=None, yapi=False, gaz=None):
    """ds.dat ve solve.out denetimi."""
    ds = open(os.path.join(CIK, ad, "ds.dat"), errors="replace").read(); so = open(os.path.join(CIK, ad, "solve.out"), errors="replace").read(); H = []
    et = re.findall(r"^et,\d+,(\d+)", ds, re.M); eks = re.findall(r"^keyo,\d+,3,(\d+)", ds, re.M)
    if not (et and eks and set(eks) == {"1"}): H.append(f"eksenel simetri/eleman {et} {eks}")
    if "SOLUTION CONVERGED" in so or not yapi:
        ink = re.findall(r"MAX DOF INC=\s*(\S+)", so)
        if re.search(r"\*\*\* ERROR", so): H.append("solve.out icinde ERROR")
        son = [m for m in re.findall(r"MAX DOF INC=\s*(\S+)\s*\n(?:.*\n)?.*CONVERGED", so)]
        if ink and son and max(abs(float(x)) for x in son) > 0.1: H.append(f"yakinsama zayif {max(son)}")
    def tab(o, m):
        a = re.search(rf"^MP,{o},{m},([\d.eE+-]+)", ds, re.M)
        return [float(a.group(1))] if a else [float(x) for l in re.findall(rf"^MPDATA,{o},{m}, ,([^!\n]*)", ds, re.M) for x in l.split(",") if x.strip()]
    if k is not None and not (len(tab("KXX", 1)) == len(k) and np.allclose(tab("KXX", 1), k)): H.append("pelet KXX")
    if E is not None and not (len(tab("EX", 1)) == len(E) and np.allclose(tab("EX", 1), E)): H.append(f"EX {tab('EX', 1)}")
    if yapi:
        if tab("ALPX", 1) != [1e-5] or not np.allclose(tab("NUXY", 1), 0.316): H.append(f"ALPX/NUXY {tab('ALPX', 1)} {tab('NUXY', 1)}")
        if not re.search(r"^tref,20\.?0*\b", ds, re.M | re.I): H.append("tref 20 degil: " + str(re.findall(r"^tref.*", ds, re.M | re.I)))
    if gaz and [float(x) for x in re.findall(r"^mp,kxx,GM,(\S+)", ds, re.M)] != gaz: H.append("gaz iletkenligi")
    denet.append((ad, H)); sorun.extend(f"model denetimi {ad}: {h}" for h in H)

def prob():
    """Mechanical tepki sondasi (W)"""
    d = {}
    for g in ("P10", "C10", "P40", "P5"):
        y = os.path.join(ayar.LOG, f"mech_{g}.log")
        if os.path.exists(y):
            for m in re.finditer(r"ISI (\S+) (-?[\d.eE+-]+) \[(\w+)\]", open(y, errors="replace").read()):
                assert m.group(3) == "W"; d[m.group(1)] = float(m.group(2))
    return d

def main():
    h, he = hedef("hedefler.csv"), hedef("hedefler_ek.csv"); P = prob()
    KT = [float(r["k_W_mK"]) for r in oku_csv(V("uo2_iletkenlik.csv"))]
    def den(ad, bek, a=None, yol="tepki sondasi"):
        a = -P[ad] if a is None else a; ok = abs(a / bek - 1) < 0.005; denge.append((ad, yol, a, bek, ok))
        if not ok: sorun.append(f"isi dengesi {ad} ({yol}): {a:.3f} W, beklenen {bek:.3f} W")
    # 1 ve 2
    ag_tab = []
    for n, k, ad in ((1, [3.0], "asama1_sabit_k"), (2, KT, "asama2_k_T")):
        A = Ag(f"asama{n}"); D = coz(f"asama{n}_01", A)[0]; T = D[:, 0]
        for e in ("04", "02", "01"):
            d = np.loadtxt(os.path.join(CIK, f"asama{n}_{e}", "sonuc.txt")); m = d[np.argmin(np.hypot(d[:, 2], d[:, 3])), 4]
            ag_tab.append((n, {"04": 0.4, "02": 0.2, "01": 0.1}[e], len(d), m)); den(f"asama{n}_{e}", 200); model(f"asama{n}_{e}", k=k)
        for b, v in (("merkez_C", T[nokta(A, 0)]), ("r2mm_C", T[nokta(A, 2)]), ("hacim_ortalama_C", hacim(A, T))): ekle(ad, b, v, h[ad, b], "C")
        ekle(ad, "yuzey_akisi_W_mm2", D[nokta(A, 4), 1] / 1e3, h[ad, "yuzey_akisi_W_mm2"], "%", 0.005)
        f = abs(ag_tab[-1][3] - ag_tab[-2][3]); ekle(ad, "merkez_ag_farki_02_01_C", f, 0.0, "C", 1)
        i = cizgi(A); yaz_csv(f"profil_asama{n}.csv", ["r_mm", "T_C"], [[f"{A.x[j]:.6f}", f"{T[j]:.4f}"] for j in i])
    # 3
    C = Ag("C10"); C.yaz("asama3"); T = coz("asama3", C)[0][:, 0]; ad = "asama3_cubuk"; i = cizgi(C)
    bes = lambda T: (T[nokta(C, RO)], T[nokta(C, 4.084)], T[nokta(C, 4)], T[nokta(C, 0)], hacim(C, T))
    ADL = ["kilif_disi_C", "kilif_ici_C", "pelet_yuzeyi_C", "merkez_C", "hacim_ortalama_C"]
    for b, v in zip(ADL, bes(T)): ekle(ad, b, v, h[ad, b], "C")
    den("asama3", 200); den("asama3", 200, tasinim(C, T), "tasinim integrali"); den("asama3_6020", 60.2); model("asama3", k=KT); model("asama3_6020", k=KT)
    yaz_csv("profil_asama3.csv", ["r_mm", "T_C"], [[f"{C.x[j]:.6f}", f"{T[j]:.4f}"] for j in i])
    yaz_csv("alan_asama3.csv", ["r_mm", "y_mm", "T_C"], [[f"{a:.6f}", f"{b:.6f}", f"{c:.4f}"] for a, b, c in zip(C.x, C.y, T)])
    # 5a, 6a
    W = coz("tarama_5a", C, 40)[:, :, 0]; model("tarama_5a", k=KT); hv = oku_csv(V("canlandirma_hedef.csv"))
    for q in range(1, 41): den("tarama_5a", 10.0 * q, tasinim(C, W[q - 1]), f"tasinim integrali, {q} kW/m")
    sat = []
    for r in oku_csv(V("guc_egrisi_hedef.csv")):
        q = int(r["q_kW_m"]); v = bes(W[q - 1]); sat.append([q] + [f"{x:.2f}" for x in v])
        for b, x in zip(ADL, v): ekle(f"asama5a_{q}kW_m", b, x, float(r[b]), "C")
    yaz_csv("guc_egrisi_5a.csv", ["q_kW_m"] + ADL, sat)
    yaz_csv("video_sicaklik.csv", ["q_kW_m", "r_mm", "T_C"], [[q, f"{C.x[j]:.6f}", f"{W[q - 1][j]:.4f}"] for q in range(1, 41) for j in i])
    for r in hv:
        q = int(r["q_kW_m"]); v = bes(W[q - 1]); ekle(f"asama6a_{q}kW_m", "pelet_yuzeyi_C", v[2], float(r["pelet_yuzeyi_C"]), "C"); ekle(f"asama6a_{q}kW_m", "merkez_C", v[3], float(r["merkez_C"]), "C")
    # 5b
    sat, G = [], oku_csv(V("guc_egrisi_aralik.csv"))
    for yd, ad in (("0.0", "tarama_5b_0"), ("0.3", "tarama_5b_03")):
        g = [r for r in G if r["yer_degistirme"] == yd]; X = coz(ad, C, 8)[:, :, 0]; model(ad, k=KT, gaz=[float(r["k_esdeger_W_mK"]) for r in g])
        for j, r in enumerate(g):
            v = bes(X[j]); q = r["q_kW_m"]; den(ad, 10 * float(q), tasinim(C, X[j]), f"tasinim integrali, {q} kW/m")
            sat.append([yd, q, r["sicak_aralik_um"], r["h_W_m2K"], r["k_esdeger_W_mK"]] + [f"{x:.2f}" for x in v])
            for b, x in zip(ADL, v): ekle(f"asama5b_yer{yd}_{q}kW_m", b, x, float(r[b]), "C")
    yaz_csv("guc_egrisi_5b.csv", list(G[0]), sat)
    # 4
    U, Z = Ag("P40"), Ag("P5"); U.yaz("asama4b"); Z.yaz("asama4c"); ET = [195950.0, 167520.0]; E2 = [2e5]
    D = {}
    for ad, A, k, E, H, q in (("4a_1", U, [3.0], E2, 40, 20), ("4a_2", U, KT, E2, 40, 20), ("4a_3", U, KT, E2, 40, 20), ("4a_6020", U, KT, E2, 40, 6.02), ("4b", U, KT, ET, 40, 20), ("4c", Z, KT, ET, 5, 20), ("4c_Esabit", Z, KT, E2, 5, 20)):
        t = coz("isil_" + ad, A)[0][:, 0]; d = coz("yapi_" + ad, A)[0]; D[ad] = (A, d, H)
        den("isil_" + ad, q * H); model("isil_" + ad, k=k); model("yapi_" + ad, E=E, yapi=True)
        f = np.max(abs(d[:, 0] - t)[A.kose]); denet.append((f"aktarim {ad}", [] if f < 0.05 else [f"sicaklik farki {f:.3f} C"]))
        if f >= 0.05: sorun.append(f"sicaklik aktarimi {ad}: {f:.3f} C")
        i = cizgi(A, kose=True)
        if ad != "4a_6020": yaz_csv(f"profil_asama{ad}.csv", ["r_mm", "sigma_r", "sigma_t", "sigma_z"], [[f"{A.x[j]:.6f}", f"{d[j,1]:.4f}", f"{d[j,3]:.4f}", f"{d[j,2]:.4f}"] for j in i])
    def ger(ad):
        A, d, H = D[ad]; y, m, u = nokta(A, R), nokta(A, 0), nokta(A, R, H)
        return dict(yuzey_cevresel_MPa=d[y, 3], yuzey_eksenel_MPa=d[y, 2], merkez_cevresel_MPa=d[m, 3], merkez_eksenel_MPa=d[m, 2], uc_yuzey_cevresel_MPa=d[u, 3], uc_disa_acilma_um=(d[u, 4] - d[y, 4]) * 1e3)
    for ad, ha in (("4a_1", "asama4_sabit_k"), ("4a_2", "asama4_k_T"), ("4a_3", "asama4_cubuk")):
        for b, v in ger(ad).items():
            if (ha, b) in h: ekle(ha, b, v, h[ha, b], "%")
    s6 = ger("4a_6020")["yuzey_cevresel_MPa"]
    ekle("asama4_cubuk", "6.020kW_m_yuzey_cevresel_MPa", s6, 146.0, "%"); ekle("asama4_cubuk", "146MPa_a_ulasan_guc_kW_m", 6.020 * 146 / s6, h["asama4_cubuk", "146MPa_a_ulasan_guc_kW_m"], "%")
    for ad, ha in (("4a_3", "asama4a_denetim_H40"), ("4b", "asama4b_E_sicakliga_bagli_H40"), ("4c", "asama4c_pelet_H5"), ("4c_Esabit", "asama4c_pelet_H5_E_sabit")):
        for b, v in ger(ad).items(): ekle(ha, b, v, he[ha, b], None if b.startswith("uc_yuzey") else "%")
    for ad in ("4b", "4c"):
        A, d, H = D[ad]; yaz_csv(f"alan_asama{ad}.csv", ["r_mm", "y_mm", "sigma_r", "sigma_t", "sigma_z"], [[f"{A.x[j]:.6f}", f"{A.y[j]:.6f}", f"{d[j,1]:.4f}", f"{d[j,3]:.4f}", f"{d[j,2]:.4f}"] for j in range(len(A.no))])
    A, d, H = D["4c"]; yaz_csv("sekil_4c.csv", ["r_mm", "y_mm", "ur_um", "uy_um"], [[f"{A.x[j]:.6f}", f"{A.y[j]:.6f}", f"{d[j,4]*1e3:.5f}", f"{d[j,5]*1e3:.5f}"] for j in range(len(A.no))])
    # 6b
    if os.path.exists(os.path.join(CIK, "yapi_6b", "sonuc.txt")):
        t = coz("isil_6b", Z, 25)[:, :, 0]; X = coz("yapi_6b", Z, 25); model("isil_6b", k=KT); model("yapi_6b", E=ET, yapi=True); sat = []
        f = np.max(abs(X[:, Z.kose, 0] - t[:, Z.kose])); denet.append(("aktarim 6b (25 guc)", [] if f < 0.05 else [f"{f:.3f} C"]))
        if f >= 0.05: sorun.append(f"sicaklik aktarimi 6b: {f:.3f} C")
        y, m, u = nokta(Z, R), nokta(Z, 0), nokta(Z, R, 5)
        for r in hv[:25]:
            q = int(r["q_kW_m"]); d = X[q - 1]; a = f"asama6b_{q}kW_m"
            ekle(a, "yuzey_cevresel_MPa", d[y, 3], float(r["yuzey_cevresel_MPa"]), "%"); ekle(a, "merkez_cevresel_MPa", d[m, 3], float(r["merkez_cevresel_MPa"]), "%")
            ho = float(r["uc_disa_acilma_um"]); ekle(a, "uc_disa_acilma_um", (d[u, 4] - d[y, 4]) * 1e3, ho, "%", max(0.03, 0.01 / ho))
            sat += [[q, n, f"{t[q-1][j]:.4f}", f"{d[j,1]:.4f}", f"{d[j,3]:.4f}", f"{d[j,2]:.4f}", f"{d[j,4]*1e3:.5f}", f"{d[j,5]*1e3:.5f}"] for j, n in enumerate(Z.no)]
        yaz_csv("video_pelet.csv", ["q_kW_m", "dugum", "T_C", "sigma_r", "sigma_t", "sigma_z", "ur_um", "uy_um"], sat)
    yaz_csv("ansys_sonuclar.csv", ["asama", "buyukluk", "ansys", "hedef", "fark"], [[s["asama"], s["buyukluk"], f"{s['ansys']:.4f}", f"{s['hedef']:.4f}", f"{s['fark']:.4f}"] for s in satir])
    json.dump(dict(satir=satir, sorun=sorun, denet=denet, denge=denge, ag=ag_tab, boy={k: [len(a.no), len(a.el)] for k, a in (("C10", C), ("P40", U), ("P5", Z))}), open(os.path.join(ayar.IS, "ozet.json"), "w"), default=lambda o: o.item(), indent=1)
    kab = [s for s in satir if s["ok"] is not None]
    print(f"{len(kab)} olcutten {sum(bool(s['ok']) for s in kab)} tuttu; {len(denet)} model denetimi, {len(denge)} isi dengesi; sorun {len(sorun)}"); print("\n".join(sorun))
if __name__ == "__main__": main()
