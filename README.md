# Yakıt çubuğunda sıcaklık ve ısıl gerilme (Ansys Student 2026 R1)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25545911.svg)](https://doi.org/10.5281/zenodo.25545911) [![denetim](https://github.com/themakinaci/fuel-rod-thermal-stress-fea/actions/workflows/denetim.yml/badge.svg)](https://github.com/themakinaci/fuel-rod-thermal-stress-fea/actions/workflows/denetim.yml)

Temperature and thermal stress in a fresh PWR fuel rod: steady-state conduction through pellet, gap and cladding, and elastic thermal stress in the UO₂ pellet. Axisymmetric Ansys Mechanical models are checked against a semi-analytical solution and a 270° 3D model. All runs are scripted; solver logs and results (CSV) are included. Documentation is in Turkish.

Taze bir basınçlı su reaktörü (PWR) yakıt çubuğunda sıcaklık dağılımı ve bunun UO₂ pelette oluşturduğu ısıl gerilme. Soru: Güç arttıkça pelet ne kadar ısınır, yüzeyi hangi güçte dayanımını aşar? Aynı problem elle (yarı analitik), 2B eksenel simetrik ve 3B Ansys modeliyle çözüldü.

![Tam çubukta sıcaklık, 3B model, 20 kW/m](gorsel/ansys_3b_sicaklik.png)

*Tam çubukta sıcaklık (°C), 20 kW/m. Ansys Mechanical, 270° 3B model.*

## Sonuç

20 kW/m doğrusal güçte pelet merkezi 934 °C, yüzeyi 486 °C'dir. Sıcak merkez genleşmek ister, daha soğuk olan yüzey buna direnir: Merkez basma, yüzey çekme altında kalır. 10 mm boyundaki gerçek pelette yüzey gerilmesi **5.5–6.7 kW/m** arasında malzemenin dayanımına ulaşır. Deneylerde ilk radyal çatlak yaklaşık 6 kW/m'de görülmüştür (Oguma 1983). PWR'lerde ortalama güç 17–19 kW/m olduğundan pelet olağan çalışmada çatlaktır; bu bir arıza değildir, parçaları metal kılıf tutar.

![Güç arttıkça sıcaklık ve gerilme](gorsel/yakit_cubugu.gif)

*Ansys sonuçlarından canlandırma. Solda pelet, gaz aralığı ve kılıfın enine kesiti, sağda 10 mm'lik peletin boyuna kesiti. Çatlak çizimi temsilidir. Tam çözünürlük: [yakit_cubugu.mp4](gorsel/yakit_cubugu.mp4).*

## Problem

| Büyüklük | Değer | Kaynak |
|---|---|---|
| Pelet yarıçapı, gaz aralığı, kılıf kalınlığı | 4.000, 0.084, 0.610 mm | NUREG-1754, Tablo 2-1 |
| Doğrusal güç | 20 kW/m (0.3979 W/mm³); tarama 1–40 kW/m | seçilen örnek |
| UO₂ iletkenliği | sıcaklığa bağlı, %95 yoğunluk | IAEA-TECDOC-1496 |
| Kılıf iletkenliği | sıcaklığa bağlı | PNNL-29728, Bölüm 3.1.1 |
| Gaz aralığı, su tarafı | 5700 ve 34000 W/(m²·K) | MIT 22.06, ödev 4 |
| Su sıcaklığı | 300 °C | varsayım |
| UO₂ E, ν | 200 GPa ya da E(T); 0.316 | Kobayashi vd., OSTI 7137964, MATPRO |
| UO₂ genleşme katsayısı | 1.0×10⁻⁵ 1/K (gerilmede sabit) | PNNL-29728, Bölüm 2.1.4'teki bağıntının ortalaması |
| UO₂ dayanımı | 146 MPa (oda sıcaklığı deneyi); MATPRO bağıntısı | ORNL 2021; MATPRO-V11 |

## Çözüm

Pelette $q'$ doğrusal gücü düzgün üretilirse iletkenlik integrali merkez sıcaklığını doğrudan verir:

$$\int_{T_s}^{T_0}k(T)\thinspace dT=\frac{q'}{4\pi}$$

Uzun silindirde yüzey ve merkez gerilmesi, ortalama sıcaklıktan sapmayla belirlenir:

$$\sigma_\theta(R)=\frac{\alpha E}{1-\nu}\thinspace (T_{ort}-T_s),\qquad \sigma_\theta(0)=\frac{\alpha E}{2(1-\nu)}\thinspace (T_{ort}-T_0)$$

Adım adım türetme ve sağlaması: [turetme.md](turetme.md).

## Doğrulama

| Büyüklük (20 kW/m) | Elle / bağımsız sayısal | Ansys 2B | Ansys 3B |
|---|---|---|---|
| Pelet merkezi | 933.87 °C | 933.75 °C | 933.91 °C |
| Pelet yüzeyi | 486.33 °C | 486.33 °C | 486.33 °C |
| Kılıf içi, dışı | 346.72, 319.94 °C | 346.72, 319.94 °C | 346.72, 319.94 °C |
| Yüzey gerilmesi, uzun pelet, sabit E | 611.7 MPa | 611.5 MPa | – |
| Yüzey gerilmesi, uzun pelet, E(T) | 566.0 MPa | 565.9 MPa | – |
| Yüzey gerilmesi, 10 mm'lik pelet, E(T) | 530.3 MPa | 530.2 MPa | 531.2 MPa |
| Uçların dışa açılması, 10 mm'lik pelet | 3.86 µm | 3.86 µm | 3.86 µm |

Sıcaklıklar ve sabit E'li uzun pelet kapalı bağıntılarla, öteki iki gerilme satırı ayrıca yazılan bir sonlu eleman koduyla (`betik/gerilme_ek.py`) hesaplandı. 2B modellerde önceden belirlenen 322 kabul ölçütünün hepsi sağlandı (sıcaklıkta 2 °C, gerilmede %3).

![Ansys ile elle çözüm](gorsel/grafik_3_dogrulama.png)

**Yakınsama uyarısı.** Mechanical'in varsayılan ısı yakınsama ölçütüyle tam çubuk modeli erken durdu ve merkezi 929.3 °C verdi. Isı dengesi bu çözümde de tutuyordu, yani denge denetimi hatayı göstermedi. Hata ancak elle çözümle karşılaştırınca ortaya çıktı; ölçüt sıkılaştırılınca sonuç 933.75 °C oldu.

## Sıcaklık

![Sudan pelet merkezine sıcaklık](gorsel/grafik_1_kesit.png)

En büyük tek düşüş 0.084 mm'lik gaz aralığındadır: 140 °C. Sonuçtaki en büyük belirsizlik de buradan gelir. Gaz aralığı güçle birlikte daralır; bunu hesaba katan ikinci model, pelet parçalarının dışa kayma oranına göre bir bant verir:

![Güce karşı sıcaklık](gorsel/grafik_2_guc.png)

Üst kenarda parçalar kaymaz, alt kenarda soğuk aralığın %30'u kapanır. 20 kW/m'de merkez 930–1017 °C arasındadır. Sabit 5700 W/(m²·K) değeri bu güçte bandın içindedir, 40 kW/m'de ise bandın üstünde kalır.

Gaz aralığı modeli Halden reaktöründeki IFA-432 deneyinin ölçümleriyle sınandı. Bu karşılaştırma Python modeline aittir, Ansys çözümüne değil:

![Halden ölçümü](gorsel/grafik_4_halden.png)

%30 kayma varsayımıyla fark 20 kW/m'ye kadar en çok 33 °C, 30 kW/m'de 1. çubukta 25 °C, 3. çubukta 74 °C'dir. Bu uyum %30 varsayımını kanıtlamaz; FRAPCON-4.0 ilk güç yükseltmesinde %5.5 kullanır ve bu değer PWR çubuğunun merkezini 20 kW/m'de 1002 °C yapar. Ölçümler rapordaki eğrilerden okundu (okuma payı yaklaşık 10 °C). Bu çubuklar PWR çubuğundan kalındır, ortaları deliktir ve yakıtları %10 zenginleştirilmiştir.

## Isıl gerilme ve çatlama

![Çevresel gerilme, 3B model](gorsel/ansys_3b_cevresel.png)

*10 mm'lik pelette çevresel gerilme (MPa), 20 kW/m.*

![Güce karşı yüzey gerilmesi](gorsel/grafik_5_catlama.png)

Dayanımın üstündeki gerilmeler gerçekte oluşmaz, pelet çatlar. Çatlağın kendisi modellenmedi; bulunan yalnız başladığı güçtür.

| 2B sıcaklık, tam çubuk | 2B çevresel gerilme, 10 mm'lik peletin üst yarısı |
|---|---|
| ![](gorsel/ansys_2b_sicaklik.png) | ![](gorsel/ansys_2b_cevresel.png) |

## Ağ

![3B ağ](gorsel/ansys_3b_ag.png)

*Renkler sıcaklık değil eleman kalitesidir. Gaz halkası 0.084 mm kalınlıkta olduğu için kalitesi düşüktür (en az 0.15).*

| Model | Düğüm | Eleman |
|---|---|---|
| 2B tam çubuk | 14 999 | 4 900 |
| 2B uzun pelet (40 mm) | 12 281 | 4 000 |
| 2B gerçek pelet (yarısı, 5 mm) | 6 181 | 2 000 |
| 3B tam çubuk, 3B pelet | 74 860, 75 317 | 17 328, 17 472 |

Hepsi ikinci dereceden elemandır. 2B pelette eleman boyu 0.2 mm'den 0.1 mm'ye inince merkez sıcaklığı 0.12 °C değişti.

## Modelin sınırları

- **Taze yakıt.** Yanma ilerledikçe UO₂ iletkenliği düşer, gaz aralığı kapanır; bunlar modelde yoktur.
- **Gaz aralığı.** Kayma oranı, pürüzlülük payı ve kılıfı büzen basınçlar varsayımdır.
- **Isı üretimi düzgün.** Gerçekte yüzeye yakın bölge daha çok ısı üretir; yüzey/merkez oranı 1.04–1.17 varsayılırsa merkez 5–21 °C daha soğuk çıkar.
- **İletkenlik belirsizliği.** UO₂ iletkenliğindeki ±%10 pay, merkezi 20 kW/m'de 885–996 °C arasında oynatır.
- **Doğrusal elastik.** Sürünme, çatlama ve çatlakların ısı iletimine etkisi yoktur.
- **Pelet geometrisi ve malzeme.** Pelet düz silindirdir; gerçek peletlerin uçlarındaki çanak ve pah yoktur. Dış basınç ve kılıf teması hesaba katılmaz. Gerilmede α ve ν sabittir. E(T) bağıntısı 1300 °C'ye kadar geçerlidir, gerilme taraması bu yüzden 25 kW/m'de biter.
- **Dayanım dağılır.** 146 MPa ve MATPRO değerleri ortalama davranıştır; tek tek peletlerde çatlama gücü farklı olur.
- **Su sıcaklığı 300 °C sabittir.** Çubuk boyunca 277–325 °C arasındaki değişim merkezi −33 ile +36 °C oynatır.

Bütün hedef karşılaştırmaları, kararlar ve karşılaşılan sorunlar: [sonuclar.md](sonuclar.md).

## Klasörler

```
betik/     elle çözüm, Ansys betikleri (SpaceClaim, Workbench, Mechanical), son işlem
veri/      malzeme tabloları ve Ansys'ten önce hesaplanan hedefler
sonuc/     Ansys sonuçları: profiller, alanlar, güç taramaları, ağlar
gorsel/    Ansys görüntüleri, grafikler ve canlandırma
log/       çözücü ve sürücü kayıtları
```

## Çalıştırma

Elle çözüm ve grafikler Ansys gerektirmez (Python):

```bash
pip install -r requirements.txt
python betik/elle_cozum.py     # hedefler ve malzeme tabloları
python betik/gerilme_ek.py     # E(T) ve 10 mm'lik pelet
python betik/aralik.py         # gaz aralığı modeli
python betik/halden.py         # Halden karşılaştırması
python betik/belirsizlik.py    # belirsizlik tablosu
python betik/canlandirma.py    # 1–40 kW/m hedefleri
python betik/grafik.py         # README grafikleri
python betik/video.py          # canlandırma (ffmpeg gerekir)
```

`betik/denetim.py` bu hesapları baştan koşar, kayıtlı değerlerle karşılaştırır ve Ansys sonuçlarını 322 ölçütle yeniden sınar; GitHub her değişiklikte çalıştırır. Ansys çözümünün kendisini yinelemez. Son iki betik depodaki `sonuc/` dosyalarını okur; Ansys'i yeniden koşmak gerekmez. Ansys çözümlerinin sırası ve her betiğin görevi: [betik/calistir.md](betik/calistir.md). Ansys Student 2026 R1 ve Windows gerekir; bütün modeller öğrenci lisansının sınırları içindedir.

## Kaynaklar

- NUREG-1754, *A New Comparative Analysis of LWR Fuel Designs*. [NRC](https://www.nrc.gov/docs/ml0136/ml013650469.pdf)
- IAEA-TECDOC-1496, *Thermophysical properties database of materials for light water reactors and heavy water reactors*. [IAEA](https://www-pub.iaea.org/MTCD/Publications/PDF/te_1496_web.pdf)
- PNNL-29728, *MatLib-1.0: Nuclear Material Properties Library*. [NRC](https://www.nrc.gov/docs/ML2009/ML20099A090.pdf)
- MIT OpenCourseWare 22.06, *Engineering of Nuclear Systems*, 2010, ödev 4. [OCW](https://ocw.mit.edu/courses/22-06-engineering-of-nuclear-systems-fall-2010/MIT22_06F10_pset04.pdf)
- *Computer model for the UO₂ elastic modulus*. [OSTI 7137964](https://www.osti.gov/biblio/7137964)
- K. Kobayashi, D. Kumar, S. B. Alam, *AI-Driven Non-Intrusive Uncertainty Quantification of Advanced Nuclear Fuels for Digital Twin-Enabling Technology*: UO₂ için sabit E = 200 GPa (BISON kılavuzundan aktarıyor). [arXiv:2211.13687](https://arxiv.org/abs/2211.13687)
- MATPRO-Version 11: ν ve kırılma dayanımı. [OSTI 6442256](https://www.osti.gov/biblio/6442256)
- *Transverse Rupture Strength of Uranium Dioxide*, ORNL/SPR-2021/2225. [OSTI 1887716](https://www.osti.gov/biblio/1887716)
- NUREG/CR-6739 Cilt 2, *FRAPTRAN: Integral Assessment*, Ek A: IFA-432 ölçümleri. [NRC](https://www.nrc.gov/docs/ML0129/ML012960311.pdf)
- FRAPCON-4.0 kod açıklaması: parça kayması. [NRC](https://www.nrc.gov/docs/ML1611/ML16118A427.pdf)
- M. Oguma, *Nuclear Engineering and Design* 76 (1983) 35–45. Özgün makale görülmedi; değer INL/JOU-21-61759'dan aktarıldı. [INL](https://inldigitallibrary.inl.gov/sites/sti/sti/Sort_32107.pdf)
- AP1000 DCD, Tablo 4.1-1: ortalama doğrusal güç 5.20 ve 5.72 kW/ft. [NRC](https://www.nrc.gov/docs/ML1117/ML11171A443.pdf)

## Lisans

Kod [MIT](LICENSE), metinler, görseller ve veriler [CC BY 4.0](LICENSE-CONTENT.md) lisanslıdır. Serbestçe kullanılabilir; tek koşul atıftır: *themakinaci, fuel-rod-thermal-stress-fea, github.com/themakinaci/fuel-rod-thermal-stress-fea*.

---

**English.** Fresh PWR fuel rod at 20 kW/m: pellet centre 934 °C, pellet surface 486 °C. In a 10 mm pellet the surface hoop stress reaches the UO₂ strength at 5.5–6.7 kW/m, consistent with the reported onset of radial cracking at about 6 kW/m (Oguma 1983) and well below the PWR core-average power of 17–19 kW/m. Pellet cracking is expected in normal operation; the cladding holds the fragments. 2D axisymmetric Ansys results agree with the semi-analytical solution within 0.15 °C and with a 3D model within 0.2 °C and 0.4 % in stress. License: code MIT, all other content CC BY 4.0.
