"""6. aşamanın (video verisi) hedefleri: güç 1 kW/m adımlarla artarken sıcaklık ve 10 mm'lik peletin gerilmesi."""
import csv, os
import numpy as np
import elle_cozum as M, gerilme_ek as G

if __name__ == "__main__":
    C = 273.15
    with open(os.path.join(M.VERI, "canlandirma_hedef.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["q_kW_m", "pelet_yuzeyi_C", "merkez_C", "yuzey_cevresel_MPa", "merkez_cevresel_MPa", "uc_disa_acilma_um"])
        for q in range(1, 41):
            _, _, ts, T = M.cubuk(q * 1e3); s = ["", "", ""]
            if q <= 25:      # E(T) bağıntısı 1300 °C'ye kadar geçerli
                g = G.coz(5e-3, 64, 80, lambda x: np.interp(x, M.r, T), G.E_fink)
                s = [f"{g['yuzey_cevresel']:.2f}", f"{g['merkez_cevresel']:.2f}", f"{g['uc_disa_acilma_um']:.4f}"]
            w.writerow([q, f"{ts - C:.2f}", f"{T[0] - C:.2f}", *s])
