"""Girdilerdeki belirsizlik merkez sıcaklığını ne kadar oynatır? Tek tek değişim ve Monte Carlo."""
import csv, os
import numpy as np
from scipy.integrate import cumulative_simpson
import elle_cozum as M
from elle_cozum import trapz

TT = np.linspace(500, 3100, 5201)
IF = cumulative_simpson(M.k_uo2(TT), x=TT, initial=0)

def coz(q=20e3, fk=1.0, hg=M.HGAP, dkz=0.0, hsu=M.HSU, tsu=M.TSU, I=IF):
    tco = tsu + q / (2 * np.pi * M.RCO * hsu); tci = tco
    for _ in range(30): tci = tco + q * np.log(M.RCO / M.RCI) / (2 * np.pi * (M.k_zr((tco + tci) / 2) + dkz))
    ts = tci + q / (2 * np.pi * M.RF * hg)
    x = np.linspace(0, 1, 201)
    T = np.interp(np.interp(ts, TT, I) + q / (4 * np.pi * fk) * (1 - x**2), I, TT)
    return ts - 273.15, T[0] - 273.15, trapz(T * 2 * x, x) - 273.15

if __name__ == "__main__":
    s = [("temel", *coz())]
    for ad, kw in (("UO2 iletkenligi -%10", dict(fk=.9)), ("UO2 iletkenligi +%10", dict(fk=1.1)), ("gaz araligi 3000 W/m2K", dict(hg=3000)), ("gaz araligi 10000 W/m2K", dict(hg=10000)),
                   ("gaz araligi 30000 W/m2K", dict(hg=30000)), ("kilif iletkenligi -1.9", dict(dkz=-1.9)), ("kilif iletkenligi +1.9", dict(dkz=1.9)), ("su tarafi -%20", dict(hsu=.8 * M.HSU)), ("su sicakligi 277 C", dict(tsu=550.15)), ("su sicakligi 325 C", dict(tsu=598.15))):
        s.append((ad, *coz(**kw)))
    for bu in (0, 20, 40, 60):
        s.append((f"PNNL iletkenligi, yanma {bu} GWd/tU", *coz(I=cumulative_simpson(M.k_uo2_pnnl(TT, bu), x=TT, initial=0))))
    g = np.random.default_rng(1); n = 20000
    mc = np.array([coz(fk=a, hg=b, dkz=c, hsu=d) for a, b, c, d in zip(g.normal(1, .083, n), g.uniform(3000, 10000, n), g.normal(0, 1.9, n), M.HSU * g.normal(1, .1, n))])
    p = np.percentile(mc, (2.5, 50, 97.5), axis=0)
    for ad, v in zip(("MC %2.5", "MC %50", "MC %97.5"), p): s.append((ad, *v))
    with open(os.path.join(M.VERI, "belirsizlik.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["durum", "pelet_yuzeyi_C", "merkez_C", "hacim_ortalama_C"]); w.writerows([(a, *(f"{x:.1f}" for x in b)) for a, *b in s])
    for a, *b in s: print(f"{a:38s}", *(f"{x:8.1f}" for x in b))
