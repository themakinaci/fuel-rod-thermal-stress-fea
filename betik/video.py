"""README'deki canlandirma: Ansys sonuclarindan gorsel/yakit_cubugu.mp4 ve .gif uretir (ffmpeg gerekir).
Kullanim: python betik/video.py [--kare]   (--kare: yalniz birkac deneme karesi, klasore video_kare_*.png)"""
import os, subprocess, sys
from types import SimpleNamespace
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import elle_cozum as M
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); K = os.path.join(KOK, "sonuc", "")
st = SimpleNamespace(BG="#FFFFFF", INK="#1B1F27", MUTED="#59636F", FAINT="#B9C4D3", pt=lambda px: px * 72 / 100)
W, H, FPS = 1920, 1080, 30
T0, TA, TB, TC = 1.5, 8.0, 10.0, 6.5; TOP = T0 + TA + TB + TC
ACC = "#C2410C"
# --- Ansys verisi
v = pd.read_csv(K + "video_sicaklik.csv"); rT = np.sort(v.r_mm.unique()); TT = v.pivot(index="q_kW_m", columns="r_mm", values="T_C").values      # 40 x r
nd = pd.read_csv(K + "ag_asama4c_dugum.csv"); el = pd.read_csv(K + "ag_asama4c.csv"); kose = np.unique(el[["n1", "n2", "n3", "n4"]].values)
nd = nd[nd.dugum.isin(kose)].copy(); nd["r"] = nd.r_mm.round(4); nd["y"] = nd.y_mm.round(4); nd = nd.sort_values(["y", "r"]); nr, ny = nd.r.nunique(), nd.y.nunique()
p = pd.read_csv(K + "video_pelet.csv"); p = p[p.dugum.isin(kose)].set_index(["q_kW_m", "dugum"])
al3 = lambda k: np.array([p.loc[q][k].reindex(nd.dugum).values.reshape(ny, nr) for q in range(1, 26)])
SG, UR, UY = al3("sigma_t"), al3("ur_um"), al3("uy_um"); GR, GY = nd.r.values.reshape(ny, nr), nd.y.values.reshape(ny, nr)
ara = lambda A, q: (lambda i, f: A[i] * (1 - f) + A[min(i + 1, len(A) - 1)] * f)(int(np.floor(q)) - 1, q - np.floor(q))     # kaydedilen gucler arasinda dogrusal
iR = np.argmin(abs(rT - 4)); mer, yuz = TT[:, 0], TT[:, iR]; sR = SG[:, 0, -1]; Q1, Q2 = 5.477, 6.726
KAT = 100
# --- sayfa
Y = lambda y: 1 - y / H
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=st.BG)
bg = fig.add_axes([0, 0, 1, 1], zorder=-10); bg.set_xlim(0, W); bg.set_ylim(H, 0); bg.axis("off")
def yazi(x, y, s, px, c=st.INK, w="regular", ha="left"):
    return fig.text(x / W, Y(y), s, fontsize=st.pt(px), color=c, fontweight=w, ha=ha, va="baseline")
def kutu(x0, y0, x1, y1): return fig.add_axes([x0 / W, Y(y1), (x1 - x0) / W, (y1 - y0) / H])
X0, X1, BAS, P = 1010, 1860, (115, 163, 190, 230), (54, 28, 22)
k1, k2, KY, KH = 60, 510, 130, 400; gy = (690, 960); FAZ = (X0, 275, X1, 315); BUL, ADIM = 400, 128; KW = 420
F = st.pt(19); KU = 21
yazi(X0, BAS[0], "Yakıt peleti neden çatlar?", P[0], w="semibold")
yazi(X0, BAS[1], "Taze UO₂ yakıt çubuğunda sıcaklık ve ısıl gerilme", P[1], st.MUTED)
fig.add_artist(plt.Line2D([X0 / W, X1 / W], [Y(BAS[2])] * 2, color=st.MUTED, lw=1))
yazi(X0, BAS[3], "Güç arttıkça pelet ne kadar ısınır, yüzeyi hangi güçte dayanımını aşar?", P[2], st.MUTED)
# --- 1 enine kesit
CT = plt.get_cmap("inferno"); vT = (300, 2000)
yazi(k1, KY - 38, "Enine kesit: sıcaklık", KU, w="semibold"); a1 = kutu(k1, KY - 10, k1 + KH, KY - 10 + KH); a1.axis("off"); a1.set_xlim(-5, 5); a1.set_ylim(-5, 5)
N = 560; g = np.linspace(-5, 5, N); RR = np.hypot(*np.meshgrid(g, g)); maske = np.clip((4.694 - RR) * N / 10 + .5, 0, 1)
im = a1.imshow(np.zeros((N, N, 4)), extent=(-5, 5, -5, 5), origin="lower", interpolation="bilinear", zorder=2)
for q_, c_, l_ in ((4.0, st.INK, .9), (4.084, st.INK, .9), (4.694, st.INK, 1.4)): a1.add_patch(Circle((0, 0), q_, fill=False, ec=c_, lw=l_, zorder=4))
CAT = []
for i, (th, ic) in enumerate(((12, 1.2), (84, 2.0), (150, 1.5), (223, 1.1), (297, 1.9))):
    s_ = np.linspace(4, ic, 14); w_ = np.radians(th) + .035 * np.sin(np.arange(14) * 1.7 + i) * np.linspace(0, 1, 14); CAT.append(a1.plot(s_ * np.cos(w_), s_ * np.sin(w_), color="white", lw=2, zorder=5, alpha=0)[0])
tem = a1.text(-5, -4.95, "çatlak:\ntemsili", color=st.INK, fontsize=st.pt(18), alpha=0, va="bottom", linespacing=1.3)
def olcek(x, cm, lo, hi, tik, bir):
    y = KY + KH + 14; c = kutu(x, y, x + KH, y + 12); c.imshow(np.linspace(0, 1, 256)[None], aspect="auto", cmap=cm, extent=(lo, hi, 0, 1)); c.set_yticks([]); c.set_xticks(tik)
    c.tick_params(colors=st.MUTED, labelsize=st.pt(18), length=3, pad=3)
    for s in c.spines.values(): s.set_color(st.MUTED); s.set_linewidth(.8)
    c.set_xticklabels([f"{t:g}".replace("-", "−") + (f" {bir}" if t == tik[-1] else "") for t in tik])
olcek(k1, CT, *vT, (300, 700, 1100, 1500, 1900), "°C")
# --- 2 boyuna kesit
CS = plt.get_cmap("RdBu_r"); vS = 750
yazi(k2, KY - 38, "Boyuna kesit: çevresel gerilme", KU, w="semibold"); a2 = kutu(k2, KY - 10, k2 + KH, KY - 10 + KH); a2.axis("off"); a2.set_xlim(-6.6, 6.6); a2.set_ylim(-6.6, 6.6)
olcek(k2, CS, -vS, vS, (-700, -350, 0, 350, 700), "MPa"); a2.text(-6.6, 6.5, f"biçim\ndeğişimi\n×{KAT}", color=st.MUTED, fontsize=st.pt(18), va="top", linespacing=1.3); a2.plot([-4, 4, 4, -4, -4], [-5, -5, 5, 5, -5], color=st.MUTED, lw=1.2, ls=(0, (4, 3)), zorder=1)
a2.text(0, 2.6, "basma", color="#0B1F55", fontsize=st.pt(20), ha="center", zorder=6); cek = a2.text(0, -5.55, "çekme", color="#4A0A12", fontsize=st.pt(20), ha="center", zorder=6)
KX = np.r_["1", -GR[:, :0:-1], GR]; ayna = lambda A, s: np.r_["1", s * A[:, :0:-1], A]
tam = lambda A, s: np.r_["0", s * A[:0:-1], A]
mesh = [None]
def alan(q):
    if mesh[0] is not None:
        for m in mesh[0]: m.remove()
    ur, uy, s = ara(UR, q), ara(UY, q), ara(SG, q); e = ur[0, -1] / 4.0                       # orta duzlemdeki duzgun genlesme cikarilir
    x = GR + KAT * 1e-3 * (ur - e * GR); y = GY + KAT * 1e-3 * (uy - e * GY)
    X, YY, Z = tam(ayna(x, -1), 1), tam(ayna(y, 1), -1), tam(ayna(s, 1), 1)
    pc = a2.pcolormesh(X, YY, Z, cmap=CS, vmin=-vS, vmax=vS, shading="gouraud", zorder=2)
    ke = a2.plot(np.r_[X[0], X[:, -1], X[-1, ::-1], X[::-1, 0]], np.r_[YY[0], YY[:, -1], YY[-1, ::-1], YY[::-1, 0]], color=st.INK, lw=1.4, zorder=4)[0]; mesh[0] = (pc, ke)
# --- egriler
def eksen(x, xl, yl, ty, tx):
    a = kutu(x + 62, gy[0], x + KW - 22, gy[1]); a.set_facecolor("none"); a.set_xlim(*xl); a.set_ylim(*yl)
    for s in ("top", "right"): a.spines[s].set_visible(False)
    for s in ("left", "bottom"): a.spines[s].set_color(st.MUTED)
    a.set_xticks(tx); a.set_yticks(ty); a.tick_params(colors=st.MUTED, labelsize=F, length=4); a.grid(color=st.FAINT, lw=.6, ls=":", alpha=.7); a.set_axisbelow(True); a.axvspan(17.06, 18.77, color=st.INK, alpha=.14, lw=0); return a
b1 = eksen(k1, (0, 41), (250, 2050), (500, 1000, 1500, 2000), (0, 10, 20, 30, 40)); b2 = eksen(k2, (0, 26), (0, 760), (0, 200, 400, 600), (0, 5, 10, 15, 20, 25))
for x, s in ((k1, "sıcaklık (°C)"), (k2, "yüzey gerilmesi (MPa)")): yazi(x, gy[0] - 48, s, KU, st.MUTED); yazi(x + KW - 22, gy[1] + 62, "doğrusal güç (kW/m)", KU - 1, st.MUTED, ha="right")
o1 = yazi(k1 + KW - 22, gy[0] - 18, "", KU, ha="right", w="semibold"); o2 = yazi(k2 + KW - 22, gy[0] - 18, "", KU, ha="right", w="semibold")
q40, q25 = np.arange(1, 41), np.arange(1, 26); l1, = b1.plot([], [], color=st.INK, lw=2.6); l2, = b1.plot([], [], color=st.MUTED, lw=2.2, ls=(0, (5, 3))); l3, = b2.plot([], [], color=st.INK, lw=2.6)
n1, = b1.plot([], [], "o", color=st.INK, ms=9, zorder=9); n3, = b2.plot([], [], "o", color=st.INK, ms=9, zorder=9)
b1.text(30.5, 1130, "merkez", color=st.INK, fontsize=F); b1.text(39, 480, "yüzey", color=st.MUTED, fontsize=F, ha="right"); b1.text(19.4, 1930, "PWR ort.", color=st.MUTED, fontsize=st.pt(17), va="center")
b2.text(19.3, 60, "PWR ort.", color=st.MUTED, fontsize=st.pt(17), va="center")
b2.plot([0, 25], [146, 146], color=ACC, lw=1.8); mt = M.dayanim_matpro(np.r_[300, yuz[:25]] + 273.15) / 1e6; b2.plot(np.r_[0, q25], mt, color=ACC, lw=1.8, ls=(0, (5, 3))); b2.text(10.4, 62, "dayanım", color=ACC, fontsize=F)
band = b2.axvspan(Q1, Q2, color=ACC, alpha=0, lw=0); bt = b2.text(7.3, 560, "5.5–6.7 kW/m", color=ACC, fontsize=F, alpha=0, ha="left")
# --- evreler
fa = kutu(*FAZ); fa.axis("off"); fa.set_xlim(0, TOP - T0); fa.set_ylim(0, 1); s_ = 0
for g_, ad in ((TA, "ısınma, 1–40 kW/m"), (TB, "gerilme, 1–25 kW/m"), (TC, "sonuç")):
    fa.add_patch(Rectangle((s_, .05), g_, .9, fill=False, ec=st.MUTED, lw=1)); fa.text(s_ + g_ / 2, .5, ad, color=st.MUTED, fontsize=F, ha="center", va="center", zorder=5); s_ += g_
dolgu = fa.add_patch(Rectangle((0, .05), 0, .9, color=st.FAINT, alpha=.55, lw=0))
satir = [("1", "20 kW/m'de merkez 934 °C, pelet yüzeyi 486 °C.", "Su 300 °C, gaz aralığı iletkenliği sabit 5700 W/(m²·K)."),
         ("2", "Sıcak merkez basılır, soğuk yüzey gerilir.", "Yüzey 5.5–6.7 kW/m'de dayanımını aşar, çatlak başlar."),
         ("3", "Deneyde ilk radyal çatlak yaklaşık 6 kW/m'dedir.", "Oguma 1983. Basınçlı su reaktörü (PWR) ortalaması 17–19 kW/m."),
         ("4", "Çatlak olağan çalışmada beklenir, parçaları kılıf tutar.", "Çatlak hesaplanmadı, çizimi temsilidir; gerilme çatlaksız pelet içindir.")]
pa, pb = 28, 24
bul = [[yazi(X0, BUL + j * ADIM, a, pa, st.MUTED, "semibold"), yazi(X0 + 40, BUL + j * ADIM, b, pa), yazi(X0 + 40, BUL + 40 + j * ADIM, d, pb if j != 1 else pa, st.MUTED if j != 1 else st.INK)] for j, (a, b, d) in enumerate(satir)]
ESIK = (T0 + 4.6, T0 + TA + 4.2, T0 + TA + TB - 1.6, T0 + TA + TB + .8)
yazi(X0, 948, "Ansys 2026 R1, eksenel simetrik, doğrusal elastik; elle çözümle fark en çok 0.13 °C.", 19, st.MUTED); yazi(X0, 976, "Biçim değişimi: düzgün genleşme çıkarılmıştır. Ara kareler 1 kW/m adımlı çözümlerin arasıdır.", 19, st.MUTED)
yazi(X1, H - 38, "github.com/themakinaci/fuel-rod-thermal-stress-fea", 18, st.MUTED, ha="right")
al = lambda x: float(np.clip(x, 0, 1)); ease = lambda u: u * u * (3 - 2 * u)
def guc(tv):
    u = tv - T0
    if u < TA: return "A", 1 + 39 * ease(al(u / (TA - .8)))
    u -= TA
    if u < 4: return "B", 1 + (Q2 - 1) * ease(al(u / 3.8))
    return "B", Q2 + (25 - Q2) * ease(al((u - 5) / (TB - 6)))
def kare(tv):
    e, q = guc(tv); dolgu.set_width(np.clip(tv - T0, 0, TOP - T0)); t = ara(TT, q)
    im.set_data(np.dstack([CT(np.clip((np.interp(RR, rT, t) - vT[0]) / (vT[1] - vT[0]), 0, 1))[..., :3], maske]))
    sq = np.r_[q40[q40 < q], q]; ip = lambda A: np.interp(sq, q40[:len(A)], A)
    s4 = sq if e == "A" else q40; l1.set_data(s4, np.interp(s4, q40, mer)); l2.set_data(s4, np.interp(s4, q40, yuz)); n1.set_data([q], [np.interp(q, q40, mer)])
    o1.set_text(f"{q:.1f} kW/m · merkez {np.interp(q, q40, mer):.0f} °C")
    qs = q if e == "B" else 1.0; alan(qs); s = sq if e == "B" else np.array([1.0]); l3.set_data(s, np.interp(s, q25, sR)); n3.set_data([qs], [np.interp(qs, q25, sR)])
    o2.set_text(f"{qs:.1f} kW/m · {np.interp(qs, q25, sR):.0f} MPa" if e == "B" else "")
    c = al((qs - Q1) / (Q2 - Q1)); band.set_alpha(.4 * c); bt.set_alpha(c); cek.set_alpha(al((qs - 17) / 4))
    tem.set_alpha(c)
    for L in CAT: L.set_alpha(c)
    for g_, z in zip(bul, ESIK):
        for o in g_: o.set_alpha(al((tv - z) / .6))
if "--kare" in sys.argv:
    for tv in (1.0, 6.0, T0 + TA + 4.5, TOP - .1): kare(tv); fig.savefig(os.path.join(KOK, f"video_kare_{tv:.0f}.png"), facecolor=st.BG)
    ren = fig.canvas.get_renderer(); print("tasan:", [o.get_text() for o in fig.texts if o.get_window_extent(ren).x1 > X1 + 2]); print("en buyuk fark", KAT * 1e-3 * abs(UY[-1] - UR[-1][0, -1] / 4 * GY).max()); sys.exit()
out = os.path.join(KOK, "gorsel", "yakit_cubugu.mp4"); tmp = out[:-4] + "_tmp.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
for f in range(int(TOP * FPS)): kare(f / FPS); fig.canvas.draw(); ff.stdin.write(fig.canvas.buffer_rgba().tobytes())
ff.stdin.close(); assert ff.wait() == 0; os.replace(tmp, out)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "fps=12,scale=1280:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4", out[:-3] + "gif"], check=True)
