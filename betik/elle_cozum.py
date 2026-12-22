"""Yakıt çubuğu: beş aşamanın elle (yarı analitik) çözümü ve hedef değerleri.
Çalıştırma: python betik/elle_cozum.py   -> veri/hedefler.csv, veri/uo2_iletkenlik.csv, veri/guc_egrisi_hedef.csv
"""
import csv, os
import numpy as np
from scipy.integrate import cumulative_simpson
from scipy.interpolate import interp1d
from scipy.optimize import brentq

trapz = getattr(np, 'trapezoid', None) or np.trapz        # NumPy 1.x ve 2.x
VERI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "veri")
RF, GAP, TC = 4.0e-3, 0.084e-3, 0.610e-3        # m: pelet yarıçapı, gaz aralığı, kılıf kalınlığı
RCI, RCO = RF + GAP, RF + GAP + TC
HGAP, HSU, TSU = 5700.0, 34000.0, 573.15          # W/m2K (pelet yüzeyine göre), W/m2K, K
TS, K0, Q = 700.0, 3.0, 20e3
E, NU, ALFA, DAYANIM = 200e9, 0.316, 1.0e-5, 146e6
KGAP = HGAP * RF * np.log(RCI / RF)             # gaz aralığını katı halka sayan eşdeğer iletkenlik

def k_uo2(T):
    t = T / 1000
    return 100 / (7.5408 + 17.692 * t + 3.6142 * t**2) + 6400 / t**2.5 * np.exp(-16.35 / t)

def k_zr(T):
    """Zirkonyum alaşımı, PNNL-29728 Bölüm 3.1.1 (285-1770 K, sigma = 1.9 W/mK)."""
    return 7.511 + 2.088e-2 * T - 1.45e-5 * T**2 + 7.668e-9 * T**3

def k_uo2_pnnl(T, bu=0.0):
    """UO2, %95 yoğunluk, PNNL-29728 Bölüm 2.1.1; bu: yanma (GWd/tU). Bağıl standart hata %8.3."""
    h = 1 / (1 + 396 * np.exp(-6380 / T))
    return 1 / (0.0452 + 2.46e-4 * T + 0.00187 * bu + (1 - 0.9 * np.exp(-0.04 * bu)) * 0.038 * bu**0.28 * h) + 3.5e9 / T**2 * np.exp(-16361 / T)

_T = np.linspace(300, 3100, 56001); _I = cumulative_simpson(k_uo2(_T), x=_T, initial=0)
_i, _t = interp1d(_T, _I), interp1d(_I, _T)
r = np.linspace(0, RF, 4001)
ort = lambda T: trapz(T * 2 * r, r) / RF**2

def pelet(q, ts, sabit=False):
    a = q / (4 * np.pi) * (1 - (r / RF)**2)
    return ts + a / K0 if sabit else _t(_i(ts) + a)

def dayanim_matpro(T):
    """UO2 kırılma gerilmesi (Pa), %95 yoğunluk, MATPRO FFRACS; T K, 1000 K üstünde sabit."""
    return 1.7e8 * (1 - 2.62 * 0.05)**0.5 * np.exp(-380 / (1.987 * np.minimum(T, 1000)))

def cubuk(q):
    """Su -> kılıf dışı -> kılıf içi -> pelet yüzeyi -> pelet."""
    tco = TSU + q / (2 * np.pi * RCO * HSU)
    F = lambda T: 7.511 * T + 1.044e-2 * T**2 - 1.45e-5 / 3 * T**3 + 7.668e-9 / 4 * T**4   # k_zr'nin integrali
    tci = brentq(lambda t: F(t) - F(tco) - q * np.log(RCO / RCI) / (2 * np.pi), tco, tco + 500)
    ts = tci + q / (2 * np.pi * RF * HGAP)
    return tco, tci, ts, pelet(q, ts)

def gerilme(T):
    """Uzun dolu silindir, uçları eksenel serbest, sabit E, nu, alfa: sigma_r, sigma_t, sigma_z."""
    c = ALFA * E / (1 - NU); ic = cumulative_simpson(T * r, x=r, initial=0); m = ic[-1] / RF**2
    with np.errstate(all="ignore"): y = np.where(r > 0, ic / r**2, T[0] / 2)
    return c * (m - y), c * (m + y - T), c * (2 * m - T)

if __name__ == "__main__":
    C = 273.15; h = []
    for ad, s in (("asama1_sabit_k", True), ("asama2_k_T", False)):
        T = pelet(Q, TS, s)
        h += [(ad, "merkez_C", T[0] - C), (ad, "r2mm_C", T[2000] - C), (ad, "hacim_ortalama_C", ort(T) - C), (ad, "yuzey_akisi_W_mm2", Q / (2 * np.pi * RF) / 1e6)]
        sr, st, sz = gerilme(T); a = "asama4_" + ad[7:]
        h += [(a, "yuzey_cevresel_MPa", st[-1] / 1e6), (a, "yuzey_eksenel_MPa", sz[-1] / 1e6), (a, "merkez_cevresel_MPa", st[0] / 1e6), (a, "merkez_eksenel_MPa", sz[0] / 1e6)]
    tco, tci, ts, T = cubuk(Q)
    h += [("asama3_cubuk", n, v - C) for n, v in (("kilif_disi_C", tco), ("kilif_ici_C", tci), ("pelet_yuzeyi_C", ts), ("merkez_C", T[0]), ("hacim_ortalama_C", ort(T)))]
    qc = brentq(lambda q: gerilme(cubuk(q)[3])[1][-1] - DAYANIM, 100, 20e3)
    sr, st, sz = gerilme(T)
    h += [("asama4_cubuk", "yuzey_cevresel_MPa", st[-1] / 1e6), ("asama4_cubuk", "merkez_cevresel_MPa", st[0] / 1e6), ("asama4_cubuk", "146MPa_a_ulasan_guc_kW_m", qc / 1e3)]
    os.makedirs(VERI, exist_ok=True)
    with open(os.path.join(VERI, "hedefler.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["asama", "buyukluk", "hedef"]); w.writerows([(a, b, f"{c:.4f}") for a, b, c in h])
    with open(os.path.join(VERI, "guc_egrisi_hedef.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["q_kW_m", "kilif_disi_C", "kilif_ici_C", "pelet_yuzeyi_C", "merkez_C", "hacim_ortalama_C"])
        for q in range(5, 41, 5):
            a, b, c, T = cubuk(q * 1e3); w.writerow([q] + [f"{x - C:.2f}" for x in (a, b, c, T[0], ort(T))])
    # çatlamanın başladığı güç, iki dayanım değeriyle: oda sıcaklığı deneyi (146 MPa) ve MATPRO (yüzey sıcaklığında)
    qm = brentq(lambda q: gerilme(cubuk(q)[3])[1][-1] - dayanim_matpro(cubuk(q)[2]), 100, 20e3)
    with open(os.path.join(VERI, "dayanim.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["kaynak", "dayanim_MPa", "guc_kW_m", "yuzey_C"])
        for ad, q in (("ORNL oda sicakligi", qc), ("MATPRO", qm)): w.writerow([ad, f"{gerilme(cubuk(q)[3])[1][-1] / 1e6:.1f}", f"{q / 1e3:.3f}", f"{cubuk(q)[2] - C:.1f}"])
    TT = np.arange(300, 3101, 50)
    np.savetxt(os.path.join(VERI, "uo2_iletkenlik.csv"), np.c_[TT - C, TT, k_uo2(TT)], delimiter=",", fmt=("%.2f", "%d", "%.5f"), header="T_C,T_K,k_W_mK", comments="")
    TZ = np.arange(300, 1301, 50)
    np.savetxt(os.path.join(VERI, "zirkonyum_iletkenlik.csv"), np.c_[TZ - C, TZ, k_zr(TZ)], delimiter=",", fmt=("%.2f", "%d", "%.5f"), header="T_C,T_K,k_W_mK", comments="")
    print(f"k_gap esdeger = {KGAP:.5f} W/mK; q''' = {Q / (np.pi * RF**2) / 1e9:.6f} W/mm3")
    for x in h: print("%-22s %-26s %10.3f" % x)
