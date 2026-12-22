"""Gaz aralığı modelinin Halden IFA-432 ölçümleriyle sınanması (1. ve 3. çubuk, ilk güç yükseltmesi).
Ölçümler NUREG/CR-6739 Cilt 2 (ML012960311), Şekil A.1 ve A.2'deki üst ısılçift eğrisinden okundu; okuma payı yaklaşık 10 °C.
Tahminler ölçüm görülmeden hesaplandı (aralik.py'nin ilk hali); buradaki değerler düzeltilmiş modelindir, fark en çok 5 °C."""
import csv, os
import elle_cozum as M, aralik as A

IN = 25.4e-3
CUBUK = {1: (0.4204 / 2 * IN, 0.0045 * IN), 3: (10.833e-3 / 2, 0.0015 * IN)}   # pelet yarıçapı, soğuk aralık; 3. çubuğun çapı Tablo B.2'den
KILIF, DELIK, TCO = 0.0370 * IN, 0.069 / 2 * IN, 247 + 273.15                  # TCO: 240 °C su için varsayım
OLCUM = {1: {5: 380, 7.5: 464, 10: 512, 12.5: 568, 15: 678, 17.5: 763, 20: 821, 22.5: 899, 25: 965, 27.5: 1034, 30: 1113},
         3: {5: 349, 7.5: 406, 10: 455, 12.5: 498, 15: 549, 17.5: 599, 20: 649, 22.5: 696, 25: 743, 27.5: 782, 30: 822}}

def tahmin(cubuk, q, yer):
    rf, g = CUBUK[cubuk]
    b = A.basinc_buzulmesi(rf + g, rf + g + KILIF, 540.0, po=3.4e6, pi=0.2e6)  # iç basınç varsayım
    return A.coz(q * 1e3, yer, rf, g, KILIF, DELIK, tco=TCO, basinc=b)["t0"] - 273.15

if __name__ == "__main__":
    with open(os.path.join(M.VERI, "halden.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["cubuk", "q_kW_m", "olculen_C", "model_yer0_C", "model_yer03_C"])
        for c, o in OLCUM.items():
            for q, t in o.items(): w.writerow([c, q, t, *(f"{tahmin(c, q, y):.0f}" for y in (0.0, 0.3))])
