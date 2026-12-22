# Yakıt peletinin sıcaklığı ve ısıl gerilmesi: türetme

**Varsayımlar.** Kararlı durum; eksen boyunca değişmeyen, eksenel simetrik, deliksiz (dolu) pelet; pelet içinde düzgün ısı üretimi; $k$ yalnız sıcaklığa bağlı. Gerilme için: uzun silindir, doğrusal elastik ve izotrop malzeme, sabit $E$, $\nu$, $\alpha$, yüzeyde ve uçlarda dış yük yok.

**Gösterim.** $R$ pelet yarıçapı, $R_i$ ve $R_o$ kılıfın iç ve dış yarıçapı, $q'$ doğrusal güç, $q'''=q'/(\pi R^2)$ hacimsel ısı üretimi, $T_0$ merkez, $T_s$ pelet yüzeyi, $T_{ort}$ hacim ortalaması, $T_{ref}$ gerilmesiz sıcaklık. $T_{su}$ su sıcaklığı, $T_{co}$ ve $T_{ci}$ kılıfın dış ve iç yüzey sıcaklığı; $h_{su}$ ve $h_g$ su tarafının ve gaz aralığının ısı geçiş katsayısı; $k$ ve $k_z$ peletin ve kılıfın ısı iletkenliği. $E$ esneklik modülü, $\nu$ Poisson oranı, $\alpha$ ısıl genleşme katsayısı.

## 1. Pelette sıcaklık

Yarıçapı $r$ olan silindirin içinde üretilen ısı, onun yüzeyinden iletimle çıkar:

$$-k(T)\frac{dT}{dr}\thinspace 2\pi r=q'''\pi r^2\quad\Longrightarrow\quad k(T)\frac{dT}{dr}=-\frac{q'''r}{2}$$

$r$'den $R$'ye integral alınır:

$$\int_{T_s}^{T(r)}k(T)\thinspace dT=\frac{q'''}{4}\left(R^2-r^2\right)=\frac{q'}{4\pi}\left(1-\frac{r^2}{R^2}\right)\qquad(1)$$

$r=0$ için:

$$\int_{T_s}^{T_0}k(T)\thinspace dT=\frac{q'}{4\pi}\qquad(2)$$

Sağ tarafta $R$ yoktur. Doğrusal güç ve yüzey sıcaklığı aynıysa merkez sıcaklığı dolu pelette yarıçapa bağlı değildir. Çubuk içinde ise yarıçap $T_s$ üzerinden yine etkilidir.

$k$ sabitse:

$$T_0-T_s=\frac{q'}{4\pi k},\qquad T_{ort}-T_s=\frac{q'}{8\pi k}\qquad(3)$$

## 2. Sudan pelet yüzeyine

Bütün katmanlardan aynı $q'$ geçer.

| Katman | Bağıntı |
|---|---|
| Su | $T_{co}-T_{su}=\dfrac{q'}{2\pi R_o h_{su}}$ |
| Kılıf | $\displaystyle\int_{T_{co}}^{T_{ci}}k_z(T)\thinspace dT=\frac{q'}{2\pi}\ln\frac{R_o}{R_i}$ |
| Gaz aralığı | $T_s-T_{ci}=\dfrac{q'}{2\pi R\thinspace h_g}$ |

Hesap dışarıdan içeri yürür: önce $T_{co}$, sonra $T_{ci}$ ve $T_s$, en son (2) ile $T_0$.

## 3. Isıl gerilme

Denge ve uygunluk:

$$\frac{d(r\sigma_r)}{dr}=\sigma_\theta,\qquad \varepsilon_r=\frac{d(r\varepsilon_\theta)}{dr},\qquad \varepsilon_z=\text{sabit}$$

Hooke yasası (öteki yönlerde benzer):

$$\varepsilon_\theta=\frac{\sigma_\theta-\nu(\sigma_r+\sigma_z)}{E}+\alpha\thinspace (T-T_{ref})$$

Sınır koşulları: $\sigma_r(R)=0$, merkezde gerilme sonlu, $\int_0^R\sigma_z\thinspace r\thinspace dr=0$.

$J(r)=\int_0^r T\thinspace s\thinspace ds$ ve $C=\dfrac{\alpha E}{1-\nu}$ olsun; $T_{ort}=2J(R)/R^2$. Çözüm:

$$\sigma_r=C\left[\frac{J(R)}{R^2}-\frac{J(r)}{r^2}\right],\qquad \sigma_\theta=C\left[\frac{J(R)}{R^2}+\frac{J(r)}{r^2}-T\right],\qquad \sigma_z=C\left[\frac{2J(R)}{R^2}-T\right]$$

**Sağlama.**

- *Denge:* $J'=rT$ olduğundan $\dfrac{d(r\sigma_r)}{dr}=C\left[\dfrac{J(R)}{R^2}+\dfrac{J(r)}{r^2}-T\right]=\sigma_\theta$.
- *Uygunluk:* $\sigma_r+\sigma_\theta=\sigma_z$ olduğundan Hooke yasası $\varepsilon_z=\alpha(T_{ort}-T_{ref})$ verir; bu $r$'ye bağlı değildir. Aynı yoldan

$$\varepsilon_\theta=\frac{\alpha}{1-\nu}\left[(1-3\nu)\frac{J(R)}{R^2}+(1+\nu)\frac{J(r)}{r^2}\right]-\alpha T_{ref}$$

  bulunur ve $d(r\varepsilon_\theta)/dr=\varepsilon_r$ sağlanır.
- *Yüzey ve merkez:* $r=R$'de $\sigma_r=0$. $r\to0$ iken $J(r)/r^2\to T_0/2$, gerilme sonludur.
- *Eksenel kuvvet:* $\int_0^R\sigma_z\thinspace r\thinspace dr=C\thinspace [J(R)-J(R)]=0$.

$E>0$ ve $-1<\nu<1/2$ için doğrusal elastik problemin gerilme çözümü tektir; bulunan alan bütün koşulları sağladığı için aranan çözüm budur. Uçlardaki eksenel yük noktasal olarak değil toplam kuvvet olarak sıfırdır; Saint-Venant ilkesine göre fark uçlardan birkaç yarıçap uzakta kaybolur. $T_{ref}$ gerilmeye girmez, yalnız yer değiştirmeye girer.

Yüzeyde ve merkezde:

$$\sigma_\theta(R)=\sigma_z(R)=\frac{\alpha E}{1-\nu}\thinspace (T_{ort}-T_s)\qquad(4)$$

$$\sigma_\theta(0)=\sigma_r(0)=\frac{\sigma_z(0)}{2}=\frac{\alpha E}{2(1-\nu)}\thinspace (T_{ort}-T_0)\qquad(5)$$

$T_{ort}>T_s$ olduğu için yüzey çekmede, $T_{ort}<T_0$ olduğu için merkez basmadadır. UO₂ çekmede kırılgandır; ilk çatlak bu yüzden yüzeyde beklenir. Uzun silindirde yüzeydeki çevresel ve eksenel gerilme eşit olduğundan bu çözüm, çatlağın boyuna mı enine mi açılacağını söylemez.

$k$ sabitse (3) ve (4)'ten:

$$\sigma_\theta(R)=\frac{\alpha E\thinspace q'}{8\pi k\thinspace (1-\nu)}\qquad(6)$$

## 4. Sayılar (20 kW/m)

| | $T_s$ | $T_{ort}$ | $T_0$ | $\sigma_\theta(R)$ | $\sigma_\theta(0)$ |
|---|---|---|---|---|---|
| $k=3$ W/(m·K), $T_s$ verili | 426.85 °C | 692.11 °C | 957.37 °C | 775.6 MPa | −387.8 MPa |
| $k(T)$, bütün çubuk | 486.33 °C | 695.52 °C | 933.87 °C | 611.7 MPa | −348.5 MPa |

Gerilmelerde $E=200$ GPa, $\nu=0.316$, $\alpha=1.0\times10^{-5}$ 1/K alınmıştır. (4) ve (5) uzun silindir ve sabit $E$ içindir. 10 mm boyundaki pelet ve sıcaklığa bağlı $E$ için sayısal çözüm gerekir. Bütün hesap: [`betik/elle_cozum.py`](betik/elle_cozum.py).
