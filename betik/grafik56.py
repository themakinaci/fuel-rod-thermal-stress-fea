"""5. ve 6. asamanin goruntuleri: sonuc/ klasorundeki Ansys verisinden matplotlib ile cizilir."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
import ayar, isle
S = lambda a: isle.oku_csv(os.path.join(ayar.SONUC, a)); G = lambda a: os.path.join(ayar.GORSEL, a)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
f, a = plt.subplots(figsize=(10, 6.5)); A, B = S("guc_egrisi_5a.csv"), S("guc_egrisi_5b.csv"); v = lambda s, k: [float(x[k]) for x in s]
for s, ad, r, m in ((A, "sabit 5700 W/(m²·K)", "#1f5fa8", "o"), ([x for x in B if x["yer_degistirme"] == "0.0"], "hesaplanan aralık, yer değiştirme 0", "#c8553d", "s"),
                    ([x for x in B if x["yer_degistirme"] == "0.3"], "hesaplanan aralık, yer değiştirme 0.3", "#2e8b57", "^")):
    a.plot(v(s, "q_kW_m"), v(s, "merkez_C"), color=r, marker=m, label="Merkez, " + ad); a.plot(v(s, "q_kW_m"), v(s, "pelet_yuzeyi_C"), color=r, marker=m, ls="--", label="Yüzey, " + ad)
a.set(xlabel="Doğrusal güç (kW/m)", ylabel="Sıcaklık (°C)", title="5. aşama: pelet sıcaklığı ve güç (Ansys)", xlim=(0, 42), ylim=(300, 2000)); a.grid(alpha=.25); a.legend(frameon=False, fontsize=9)
f.tight_layout(); f.savefig(G("asama5_guc_egrisi.png"), dpi=200); plt.close(f)
D = S("ag_asama4c_dugum.csv"); x, y = np.array(v(D, "r_mm")), np.array(v(D, "y_mm")); no = {d["dugum"]: i for i, d in enumerate(D)}
T = [[no[e[k]] for k in t] for e in S("ag_asama4c.csv") for t in (("n1", "n2", "n3"), ("n1", "n3", "n4"))]
V = S("video_pelet.csv"); f, ax = plt.subplots(1, 3, figsize=(13, 5.2), sharey=True)
for a, q in zip(ax, (5, 15, 25)):
    s = [r for r in V if int(r["q_kW_m"]) == q]; z = np.zeros(len(D)); z[[no[r["dugum"]] for r in s]] = v(s, "sigma_t")
    c = a.tricontourf(x, y, T, z, levels=np.linspace(-750, 750, 21), cmap="RdBu_r"); a.set_aspect("equal"); a.set(title=f"{q} kW/m", xlabel="r (mm)")
ax[0].set_ylabel("y (mm)"); f.colorbar(c, ax=ax, label="Çevresel gerilme (MPa)", shrink=.85); f.suptitle("6. aşama: 10 mm'lik pelette çevresel gerilme (üst yarı, Ansys)")
f.savefig(G("asama6_cevresel.png"), dpi=200)
