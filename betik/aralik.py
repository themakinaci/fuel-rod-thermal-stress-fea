"""Gaz aralığı iletkenliğini güçle birlikte hesaplar (taze yakıt, saf helyum) ve hedef eğriyi yazar.
h = k_He/(aralık + pürüzlülük ve sıcaklık sıçraması payı) + ışınım. Pelet ve kılıf ısındıkça aralık daralır.
yer: çatlayan pelet parçalarının dışa kayarak kapattığı soğuk aralık oranı (varsayım: 0 ve 0.3)."""
import csv, os
import numpy as np
from scipy.integrate import cumulative_simpson
import elle_cozum as M

TT = np.linspace(400, 3100, 10801); I = cumulative_simpson(M.k_uo2(TT), x=TT, initial=0)
k_he = lambda T: 2.531e-3 * T**0.7146      # W/mK, PNNL-29728 Tablo 4-1
PAY, EF, EC = 10e-6, 0.80, 0.325           # m; yayma katsayıları (varsayım)
_f = lambda T: 9.8e-6 * T - 2.61e-3 + 0.316 * np.exp(-1.32e-19 / (1.38e-23 * T))   # PNNL-29728 2.1.4
_c = lambda T: -2.373e-4 + 6.721e-6 * (T - 273.15)                                  # PNNL-29728 3.1.4, çevresel
eps_f = lambda T: _f(T) - _f(293.15)       # soğuk aralık 20 °C'de tanımlı: genleşme oradan sayılır
eps_c = lambda T: _c(T) - _c(293.15)

def basinc_buzulmesi(rci, rco, T, po=15.5e6, pi=4.0e6, nu=0.34):
    """Kılıf iç yarıçapının elastik yer değiştirmesi (m), kapalı uçlu kalın boru. Basınçlar ve nu varsayım; E MATPRO."""
    E = 1.088e11 - 5.475e7 * T; k = rco**2 - rci**2
    st = (pi * (rci**2 + rco**2) - 2 * po * rco**2) / k; sz = (pi * rci**2 - po * rco**2) / k
    return rci * (st - nu * (-pi + sz)) / E

def coz(q, yer=0.0, rf=M.RF, gap=M.GAP, tc=M.TC, r0=0.0, tco=None, basinc=None):
    rci, rco = rf + gap, rf + gap + tc
    if tco is None: tco = M.TSU + q / (2 * np.pi * rco * M.HSU)
    tci = tco
    for _ in range(40): tci = tco + q * np.log(rco / rci) / (2 * np.pi * M.k_zr((tco + tci) / 2))
    if basinc is None: basinc = basinc_buzulmesi(rci, rco, (tco + tci) / 2)
    r = np.linspace(r0, rf, 801); A = rf**2 - r0**2
    ln = np.zeros_like(r) if r0 == 0 else 2 * r0**2 * np.log(rf / r)
    yuk = q / (4 * np.pi * A) * (rf**2 - r**2 - ln)
    h = 5700.0
    for _ in range(300):
        ts = tci + q / (2 * np.pi * rf * h)
        T = np.interp(np.interp(ts, TT, I) + yuk, I, TT); To = M.trapz(T * 2 * r, r) / A
        ara = max(gap * (1 - yer) - rf * M.trapz(eps_f(T) * 2 * r, r) / A + rci * eps_c((tci + tco) / 2) + basinc, 0.0)
        y = k_he((ts + tci) / 2) / (ara + PAY) + 5.670374e-8 * (ts**2 + tci**2) * (ts + tci) / (1 / EF + 1 / EC - 1)
        if abs(y - h) < 1e-8 * h: break
        h = 0.7 * h + 0.3 * y
    return dict(aralik_um=ara * 1e6, h=h, tco=tco, tci=tci, ts=ts, t0=T[0], to=To)

if __name__ == "__main__":
    with open(os.path.join(M.VERI, "guc_egrisi_aralik.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["yer_degistirme", "q_kW_m", "sicak_aralik_um", "h_W_m2K", "k_esdeger_W_mK", "kilif_disi_C", "kilif_ici_C", "pelet_yuzeyi_C", "merkez_C", "hacim_ortalama_C"])
        for y in (0.0, 0.3):
            for q in range(5, 41, 5):
                s = coz(q * 1e3, y); a = [y, q, f"{s['aralik_um']:.1f}", f"{s['h']:.1f}", f"{s['h'] * M.RF * np.log(M.RCI / M.RF):.5f}"] + [f"{s[k] - 273.15:.2f}" for k in ("tco", "tci", "ts", "t0", "to")]
                w.writerow(a); print(*a)
