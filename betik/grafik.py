"""README'deki bes grafik. Ansys sonuclarini (sonuc/), hedefleri (veri/) ve elle cozumu okur; gorsel/grafik_*.png yazar."""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import elle_cozum as M
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda f: pd.read_csv(os.path.join(KOK, "sonuc", f)); V = lambda f: pd.read_csv(os.path.join(KOK, "veri", f))
MAVI, TURUNCU, GRI = "#1F4E8C", "#C2410C", "#6B6B6B"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#DDDDDD", "grid.linewidth": .6,
                     "axes.axisbelow": True, "legend.frameon": False, "legend.fontsize": 9, "axes.titlesize": 10.5, "axes.titlelocation": "left", "savefig.dpi": 200})
C = 273.15; Q20 = 20e3; PWR = (17.06, 18.77)     # kW/m; 5.20 ve 5.72 kW/ft
def kaydet(f, ad): f.tight_layout(); f.savefig(os.path.join(KOK, "gorsel", ad), facecolor="white"); plt.close(f)
def pwr(a, y): a.axvspan(*PWR, color="#999999", alpha=.22, lw=0); a.text(sum(PWR) / 2, y, "PWR\nortalaması", color=GRI, ha="center", va="top", fontsize=8.5)

def kesit():
    p = S("profil_asama3.csv"); tco, tci, ts, T = M.cubuk(Q20); f, a = plt.subplots(figsize=(8, 4.3)); rr = np.linspace(0, 4, 11)
    for x0, x1, ad, r in ((0, 4, "UO₂ pelet", "#F3E3D3"), (4, 4.084, "", "#F2C14E"), (4.084, 4.694, "Kılıf", "#D5DCE4"), (4.694, 5.3, "Su", "#E6F1FA")):
        a.axvspan(x0, x1, color=r, lw=0); a.text((x0 + x1) / 2, 965, ad, ha="center", color=GRI)
    a.plot(np.r_[p.r_mm, 4.694, 5.3], np.r_[p.T_C, 300, 300], color=MAVI, lw=2, label="Ansys")
    a.plot(np.r_[rr, 4.084, 4.694], np.r_[np.interp(rr / 1e3, M.r, T), tci, tco] - C, "o", mfc="none", mec=TURUNCU, mew=1.4, ms=6, label="Elle çözüm")
    a.text(.08, 865, "merkez 933.8 °C"); a.text(3.9, 505, "pelet yüzeyi 486.3 °C", ha="right", va="top"); a.text(4.12, 358, "346.7 °C"); a.text(4.72, 324, "319.9 °C")
    a.annotate("gaz aralığı (0.084 mm): 140 °C düşüş", (4.042, 430), (2.9, 335), ha="center", arrowprops=dict(arrowstyle="-", color=GRI))
    a.set(xlim=(0, 5.3), ylim=(250, 1000), xlabel="Yarıçap r (mm)", ylabel="Sıcaklık (°C)"); a.legend(loc="lower left", bbox_to_anchor=(.02, .22)); a.grid(False); kaydet(f, "grafik_1_kesit.png")

def guc():
    v = S("video_sicaklik.csv"); m = v[v.r_mm == 0]; y = v[abs(v.r_mm - 4) < 1e-6]; b = S("guc_egrisi_5b.csv"); b0, b3 = (b[b.yer_degistirme == k] for k in (0, .3)); q = b0.q_kW_m
    f, a = plt.subplots(figsize=(8, 4.6)); pwr(a, 2080)
    a.fill_between(q, b3.merkez_C, b0.merkez_C, color=MAVI, alpha=.25, lw=0, label="Merkez, hesaplanan gaz aralığı"); a.plot(m.q_kW_m, m.T_C, color=MAVI, lw=2, label="Merkez, sabit 5700 W/(m²·K)")
    l, h = np.sort(np.c_[b0.pelet_yuzeyi_C, b3.pelet_yuzeyi_C], 1).T
    a.fill_between(q, l, h, color=TURUNCU, alpha=.25, lw=0, label="Pelet yüzeyi, hesaplanan gaz aralığı"); a.plot(y.q_kW_m, y.T_C, color=TURUNCU, lw=2, ls="--", label="Pelet yüzeyi, sabit 5700 W/(m²·K)")
    a.set(xlim=(0, 41), ylim=(250, 2100), xlabel="Doğrusal güç (kW/m)", ylabel="Sıcaklık (°C)"); a.legend(loc="upper left"); kaydet(f, "grafik_2_guc.png")

def dogrulama():
    T = M.cubuk(Q20)[3]; g = S("profil_asama4a_3.csv"); v = S("video_sicaklik.csv"); m = v[v.r_mm == 0].set_index("q_kW_m").T_C; h = V("canlandirma_hedef.csv").set_index("q_kW_m").merkez_C
    f, (a, b) = plt.subplots(1, 2, figsize=(9.4, 4.3), width_ratios=(1.35, 1)); a.axhline(0, color=GRI, lw=.8)
    for y, k, ls, ad in zip(M.gerilme(T), ("sigma_r", "sigma_t", "sigma_z"), (":", "-", "--"), ("radyal", "çevresel", "eksenel")):
        a.plot(M.r * 1e3, y / 1e6, color=MAVI, lw=1.8, ls=ls, label=f"{ad}, elle"); a.plot(g.r_mm[::4], g[k][::4], "o", mfc="none", mec=TURUNCU, mew=1.3, ms=5.5, label="Ansys" if k == "sigma_z" else None)
    a.set(xlim=(0, 4.1), ylim=(-780, 720), xlabel="Yarıçap r (mm)", ylabel="Gerilme (MPa)", title="Uzun pelet, sabit E, 20 kW/m"); a.legend(loc="upper left")
    b.axhline(0, color=GRI, lw=.8); b.plot(m.index, m - h, "o-", color=MAVI, ms=3.5, lw=1); b.set(xlim=(0, 41), ylim=(-.2, .1), xlabel="Doğrusal güç (kW/m)", ylabel="Ansys − elle (°C)", title="Merkez sıcaklığı farkı"); kaydet(f, "grafik_3_dogrulama.png")

def halden():
    d = V("halden.csv"); f, ax = plt.subplots(1, 2, figsize=(9.4, 4.3), sharey=True)
    for a, c, ad in zip(ax, (1, 3), ("1. çubuk, soğuk aralık 0.114 mm", "3. çubuk, soğuk aralık 0.038 mm")):
        q = d[d.cubuk == c]; a.fill_between(q.q_kW_m, q.model_yer03_C, q.model_yer0_C, color=MAVI, alpha=.2, lw=0); a.plot(q.q_kW_m, q.model_yer0_C, color=MAVI, lw=1.6, label="Model, parçalar kaymaz")
        a.plot(q.q_kW_m, q.model_yer03_C, color=MAVI, lw=1.6, ls="--", label="Model, aralığın %30'u kapanır"); a.errorbar(q.q_kW_m, q.olculen_C, yerr=10, fmt="o", color=TURUNCU, ms=4.5, lw=1, label="Ölçüm (Halden IFA-432)")
        a.set(xlim=(3.5, 31.5), ylim=(300, 1350), xlabel="Doğrusal güç (kW/m)", title=ad)
    ax[0].set_ylabel("Merkez sıcaklığı (°C)"); ax[0].legend(loc="upper left"); kaydet(f, "grafik_4_halden.png")

def catlama():
    w = S("video_pelet.csv").merge(S("ag_asama4c_dugum.csv"), on="dugum"); s = w[(abs(w.r_mm - 4) < 1e-6) & (abs(w.y_mm) < 1e-6)].sort_values("q_kW_m"); q = np.r_[0, s.q_kW_m]; g = np.r_[0, s.sigma_t]; mt = M.dayanim_matpro(np.r_[300, s.T_C] + C) / 1e6
    qq = np.linspace(1, 25, 24001); G = np.interp(qq, q, g); q1, q2 = (qq[np.argmin(abs(G - x))] for x in (np.interp(qq, q, mt), 146)); print(f"catlama araligi {q1:.2f}-{q2:.2f} kW/m")
    f, a = plt.subplots(figsize=(8, 4.6)); pwr(a, 98); a.axvspan(q1, q2, color=TURUNCU, alpha=.3, lw=0); a.plot(q, g, color=MAVI, lw=2.2, label="Yüzey gerilmesi, Ansys")
    a.plot([0, 25], [146, 146], color=TURUNCU, lw=1.6, label="Dayanım, oda sıcaklığı deneyi (146 MPa)"); a.plot(q, mt, color=TURUNCU, lw=1.6, ls="--", label="Dayanım, MATPRO"); a.axvline(6, color="black", lw=1.2, ls=":", label="İlk radyal çatlak, deney (yaklaşık 6 kW/m)")
    a.text(5.25, 745, f"hesap:\n{q1:.1f}–{q2:.1f} kW/m", color=TURUNCU, ha="right", va="top"); a.set(xlim=(0, 25.5), ylim=(0, 760), xlabel="Doğrusal güç (kW/m)", ylabel="Yüzey çevresel gerilmesi (MPa)"); a.legend(loc="upper left", bbox_to_anchor=(.27, 1)); kaydet(f, "grafik_5_catlama.png")

if __name__ == "__main__":
    for g in (kesit, guc, dogrulama, halden, catlama): g()
