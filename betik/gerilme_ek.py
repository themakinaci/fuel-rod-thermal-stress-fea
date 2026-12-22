"""Aşama 4'ün ek hedefleri: (b) sıcaklığa bağlı E, (c) 10 mm boyunda gerçek pelet. Kendi sonlu eleman çözümümüz."""
import csv, os
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import elle_cozum as M

def E_fink(T):
    """E = 2.26e11 (1 - 1.131e-4 T_C)(1 - 2.62 p), 0-1300 °C (OSTI 7137964); gözeneklilik p = 0.05; T K."""
    return 2.26e11 * (1 - 2.62 * 0.05) * (1 - 1.131e-4 * (T - 273.15))

def coz(H, nr, nz, Tr, E):
    """Eksenel simetrik, dört düğümlü eleman; y=0 simetri, y=H ve r=R serbest. Tr: r -> K."""
    x = np.linspace(0, M.RF, nr + 1); z = np.linspace(0, H, nz + 1); T = Tr(x); n = (nr + 1) * (nz + 1)
    i, j = np.meshgrid(np.arange(nr), np.arange(nz), indexing="ij"); i, j = i.ravel(), j.ravel()
    kn = lambda a, b: b * (nr + 1) + a
    nd = np.c_[kn(i, j), kn(i + 1, j), kn(i + 1, j + 1), kn(i, j + 1)]; m = len(i); dr, dz = x[1], z[1]
    dof = np.empty((m, 8), int); dof[:, 0::2] = 2 * nd; dof[:, 1::2] = 2 * nd + 1
    Te = np.c_[T[i], T[i + 1], T[i + 1], T[i]]; re = np.c_[x[i], x[i + 1], x[i + 1], x[i]]
    def BD(a, b):
        N = np.array([(1 - a) * (1 - b), (1 + a) * (1 - b), (1 + a) * (1 + b), (1 - a) * (1 + b)]) / 4
        Nr = np.array([-(1 - b), 1 - b, 1 + b, -(1 + b)]) / 2 / dr; Nz = np.array([-(1 - a), -(1 + a), 1 + a, 1 - a]) / 2 / dz
        r = re @ N; t = Te @ N; B = np.zeros((m, 4, 8))
        B[:, 0, 0::2] = Nr; B[:, 1, 1::2] = Nz; B[:, 2, 0::2] = N / r[:, None]; B[:, 3, 0::2] = Nz; B[:, 3, 1::2] = Nr
        v = M.NU; c = E(t) * np.ones(m) / ((1 + v) * (1 - 2 * v)); D = np.array([[1 - v, v, v, 0], [v, 1 - v, v, 0], [v, v, 1 - v, 0], [0, 0, 0, .5 - v]])[None] * c[:, None, None]
        e0 = np.zeros((m, 4)); e0[:, :3] = (M.ALFA * (t - 293.15))[:, None]
        return r, B, D, e0
    K = np.zeros((m, 8, 8)); F = np.zeros((m, 8)); g = 1 / 3**.5
    for a in (-g, g):
        for b in (-g, g):
            r, B, D, e0 = BD(a, b); w = r * dr * dz / 4; BT = np.einsum("eki,ekl->eil", B, D)
            K += np.einsum("eil,elj,e->eij", BT, B, w); F += np.einsum("eil,el,e->ei", BT, e0, w)
    A = coo_matrix((K.ravel(), (np.repeat(dof, 8, 1).ravel(), np.tile(dof, (1, 8)).ravel())), shape=(2 * n, 2 * n)).tocsr()
    f = np.bincount(dof.ravel(), F.ravel(), 2 * n); sab = np.r_[2 * kn(0, np.arange(nz + 1)), 2 * kn(np.arange(nr + 1), 0) + 1]
    s = np.setdiff1d(np.arange(2 * n), sab); u = np.zeros(2 * n); u[s] = spsolve(A[s][:, s], f[s])
    r, B, D, e0 = BD(0, 0); S = np.einsum("eij,ej->ei", D, np.einsum("eij,ej->ei", B, u[dof]) - e0).reshape(nr, nz, 4) / 1e6
    kenar = lambda v: (15 * v[0] - 10 * v[1] + 3 * v[2]) / 8          # eleman merkezinden kenara ikinci derece
    alt = kenar(np.moveaxis(S, 1, 0)); ust = kenar(np.moveaxis(S, 1, 0)[::-1])
    return dict(yuzey_cevresel=kenar(alt[::-1])[2], yuzey_eksenel=kenar(alt[::-1])[1], merkez_cevresel=kenar(alt)[2], merkez_eksenel=kenar(alt)[1], uc_yuzey_cevresel=kenar(ust[::-1])[2],
                uc_disa_acilma_um=(u[2 * kn(nr, nz)] - u[2 * kn(nr, 0)]) * 1e6)

if __name__ == "__main__":
    T = M.cubuk(M.Q)[3]; Tr = lambda x: np.interp(x, M.r, T); sabit = lambda t: M.E + 0 * t
    with open(os.path.join(M.VERI, "hedefler_ek.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["asama", "buyukluk", "hedef"])
        for ad, H, nz, E in (("asama4a_denetim_H40", 40e-3, 160, sabit), ("asama4b_E_sicakliga_bagli_H40", 40e-3, 160, E_fink), ("asama4c_pelet_H5", 5e-3, 80, E_fink), ("asama4c_pelet_H5_E_sabit", 5e-3, 80, sabit)):
            for k, v in coz(H, 64, nz, Tr, E).items(): w.writerow([ad, k + ("" if k.endswith("um") else "_MPa"), f"{v:.2f}"]); print(ad, k, round(float(v), 2))
