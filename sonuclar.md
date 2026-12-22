# Yakıt çubuğu: Ansys sonuçları

322 kabul ölçütünden 322 tanesi tuttu. Tutmayan değer yok.
Isı dengesi 72 denetimin 72 tanesinde %0.5 sınırının içinde. Model denetimi 35 kalemin 35 tanesinde temiz.

## Kurulum

- Ansys Student 2026 R1, Workbench ve Mechanical, toplu modda betikle.
- Geometri SpaceClaim betiğiyle: dört model (10 mm pelet, 10 mm tam çubuk, 40 mm pelet, 5 mm pelet). Analysis Type = 2D ayarının adı `GeometryImportAnalysisType`; nesne `dir()` ile dökülerek doğrulandı. Davranış eksenel simetrik.
- Tam çubukta pelet, gaz halkası ve kılıf ortak düğümlüdür (paylaşılan topoloji).
- Isı elemanı PLANE293, gerilme elemanı ikinci derece düzlem eleman, çözücü birimi mm, tonne, s, °C (gerilme MPa, ısı mW).
- Malzeme tabloları `veri/` klasöründen kelvin olarak okunup Engineering Data'ya yazıldı. Ansys'in çözücüye gönderdiği `ds.dat` dosyasından geri okunup CSV ile karşılaştırıldı.
- Hacim ortalaması düğüm ortalaması değildir; y = 0 çizgisinde 2/R² ∫ T r dr, eleman içinde Simpson kuralıyla.

## Verilen kararlar ve karşılaşılan sorunlar

- **Yakınsama ölçütü sıkılaştırıldı.** Mechanical'in varsayılan ısı ölçütü taşınım yüküne göre ölçeklenir. 3. aşamada son yinelemede sıcaklık 33 °C değişirken çözüm yakınsadı sayıldı ve merkez 929.29 °C çıktı (hedef 933.87). Ölçüt her çözümde `cnvtol,heat,,1e-7,,1e-3` yapıldı. Veri ve sınır koşulu değişmedi. Isı dengesi bu hatayı göstermemişti, çünkü taşınım doğrusaldır ve denge eksik yakınsamada da tutar.
- **Kalan küçük sıcaklık farkı (yaklaşık -0.12 °C) k tablosundandır.** Hedef sürekli bağıntıyla, Ansys 50 K aralıklı tabloda doğrusal ara değerle çözer. Aynı doğrusal tablo elle çözülünce merkez 2. aşamada 846.084, 3. aşamada 933.720 °C çıkar.
- **5b:** gaz halkasının iletkenliği her yük adımında `mp,kxx` komutuyla değiştirildi. Kullanılan değerler `ds.dat` içinden `veri/guc_egrisi_aralik.csv` ile karşılaştırıldı.
- **Güç adımları:** 5a ve 6a aynı 40 adımlı çözümden gelir (1 adım = 1 kW/m). Çözüm kararlı hal olduğu için adımlar birbirini etkilemez; 20. adım ile ayrı çözülen 3. aşama arasında en büyük fark 0.001 °C'dir.
- **6b sıcaklık aktarımı:** 25 adımlı aktarma tablosu betikle doldurulamadı (COM hatası). Isı ve gerilme modeli aynı ağı kullandığı için sıcaklık her adımda MAPDL'nin `LDREAD` komutuyla okundu. Gerilme çözümündeki sıcaklık ısı çözümüyle 25 güçte düğüm düğüm karşılaştırıldı, en büyük fark 0.0001 °C'dir. 4a, 4b ve 4c'de Mechanical'in kendi aktarımı kullanıldı.
- **Kenar ortası düğümlerinde gerilme** iki köşe düğümünün ortalamasıdır; MAPDL bu düğümlere gerilme yazmaz. Gerilme profillerinde yalnız köşe düğümleri vardır.
- **40 mm'lik pelette üst köşe değeri** hedeften %1.6 düşüktür. Bu değer ağa bağlıdır ve ölçüte girmez: 20 bin düğüm sınırı için yükseklikte eleman boyu 0.4 mm alındı, hedefi üreten kodda 0.25 mm. Ağı daha sık olan 5 mm'lik pelette fark %0.1'dir.
- **146 MPa'ya ulaşan güç:** 6.020 kW/m çözümündeki gerilmeden doğrusal orantıyla (6.020 × 146 / bulunan gerilme) hesaplandı.
- **İletişim penceresi:** ilk iki koşuda betik modeldeki son analizi sildiği için Ansys pencere açtı; pencereler elle kapatıldı. O koşuların sonucu kullanılmadı. Artık hiçbir analiz silinmiyor, her koşunun süre sınırı var ve 20 saniye açık kalan pencere algılanıp koşu kapatılıyor. Kayıt `log/surucu.log` içindedir.
- **Lisans:** iki Ansys işi aynı anda koşunca öğrenci lisansının çekirdek hakkı yetmedi. Bu lisansın yokluğu değil, eş zamanlı koşunun sonucuydu; işler sıraya alındı.
- Çözücünün 22 °C için verdiği "iletkenlik tablosunun altında" uyarısı ilk yinelemenin başlangıç sıcaklığındandır; çözümdeki sıcaklıklar tablonun içindedir.
- Hedefleri üreten betikler ve `veri/` dosyaları değiştirilmedi.
- 5. ve 6. aşamanın ağı 3. aşama ve 4c ile aynıdır.

## Ağ

| Aşama | Eleman boyu mm | Düğüm | Merkez °C |
|---|---|---|---|
| 1 | 0.4 | 821 | 957.366 |
| 1 | 0.2 | 3141 | 957.366 |
| 1 | 0.1 | 12281 | 957.366 |
| 2 | 0.4 | 821 | 846.659 |
| 2 | 0.2 | 3141 | 846.234 |
| 2 | 0.1 | 12281 | 846.116 |

Tam çubuk 14999 düğüm, 4900 eleman (yarıçapta pelet 40, gaz 3, kılıf 6; yükseklikte 100). 40 mm'lik pelet 12281 düğüm, 4000 eleman (40 x 100). 5 mm'lik pelet 6181 düğüm, 2000 eleman (40 x 50). Hepsi ikinci derece dörtgen.

## Hedef karşılaştırması

Sıcaklıkta sınır 2 °C, gerilmede ve dışa açılmada %3. Tam liste `sonuc/ansys_sonuclar.csv` içindedir.

### 1. aşama: yalnız pelet, sabit k

| Aşama | Büyüklük | Ansys | Hedef | Fark | Fark % | Durum |
|---|---|---|---|---|---|---|
| asama1_sabit_k | merkez_C | 957.37 | 957.37 | -0.000 |  | tuttu |
| asama1_sabit_k | r2mm_C | 824.74 | 824.74 | -0.000 |  | tuttu |
| asama1_sabit_k | hacim_ortalama_C | 692.11 | 692.11 | +0.000 |  | tuttu |
| asama1_sabit_k | yuzey_akisi_W_mm2 | 0.7958 | 0.7958 | -0.0000 | -0.00 | tuttu |
| asama1_sabit_k | merkez_ag_farki_02_01_C | 0 | 0 | +0.0000 |  | tuttu |


### 2. aşama: yalnız pelet, k(T)

| Aşama | Büyüklük | Ansys | Hedef | Fark | Fark % | Durum |
|---|---|---|---|---|---|---|
| asama2_k_T | merkez_C | 846.12 | 846.24 | -0.121 |  | tuttu |
| asama2_k_T | r2mm_C | 725.59 | 725.68 | -0.089 |  | tuttu |
| asama2_k_T | hacim_ortalama_C | 623.10 | 623.14 | -0.043 |  | tuttu |
| asama2_k_T | yuzey_akisi_W_mm2 | 0.7958 | 0.7958 | -0.0000 | -0.00 | tuttu |
| asama2_k_T | merkez_ag_farki_02_01_C | 0.1174 | 0 | +0.1174 |  | tuttu |


### 3. aşama: tam çubuk, 20 kW/m

| Aşama | Büyüklük | Ansys | Hedef | Fark | Fark % | Durum |
|---|---|---|---|---|---|---|
| asama3_cubuk | kilif_disi_C | 319.94 | 319.94 | +0.000 |  | tuttu |
| asama3_cubuk | kilif_ici_C | 346.72 | 346.72 | +0.000 |  | tuttu |
| asama3_cubuk | pelet_yuzeyi_C | 486.33 | 486.33 | +0.001 |  | tuttu |
| asama3_cubuk | merkez_C | 933.75 | 933.87 | -0.119 |  | tuttu |
| asama3_cubuk | hacim_ortalama_C | 695.48 | 695.52 | -0.041 |  | tuttu |


### 4a. Uzun silindir, sabit E (resmi hedef: hedefler.csv)

| Aşama | Büyüklük | Ansys | Hedef | Fark | Fark % | Durum |
|---|---|---|---|---|---|---|
| asama4_sabit_k | yuzey_cevresel_MPa | 775.49 | 775.61 | -0.122 | -0.02 | tuttu |
| asama4_sabit_k | yuzey_eksenel_MPa | 775.45 | 775.61 | -0.162 | -0.02 | tuttu |
| asama4_sabit_k | merkez_cevresel_MPa | -387.89 | -387.80 | -0.081 | -0.02 | tuttu |
| asama4_sabit_k | merkez_eksenel_MPa | -775.77 | -775.61 | -0.161 | -0.02 | tuttu |
| asama4_k_T | yuzey_cevresel_MPa | 573.73 | 573.95 | -0.217 | -0.04 | tuttu |
| asama4_k_T | yuzey_eksenel_MPa | 573.71 | 573.95 | -0.233 | -0.04 | tuttu |
| asama4_k_T | merkez_cevresel_MPa | -326.13 | -326.17 | +0.036 | +0.01 | tuttu |
| asama4_k_T | merkez_eksenel_MPa | -652.26 | -652.33 | +0.072 | +0.01 | tuttu |
| asama4_cubuk | yuzey_cevresel_MPa | 611.46 | 611.67 | -0.217 | -0.04 | tuttu |
| asama4_cubuk | merkez_cevresel_MPa | -348.44 | -348.47 | +0.030 | +0.01 | tuttu |
| asama4_cubuk | 6.020kW_m_yuzey_cevresel_MPa | 145.93 | 146.00 | -0.070 | -0.05 | tuttu |
| asama4_cubuk | 146MPa_a_ulasan_guc_kW_m | 6.023 | 6.02 | +0.0031 | +0.05 | tuttu |


### 4a. Ek denetim (hedefler_ek.csv)

| Aşama | Büyüklük | Ansys | Hedef | Fark | Fark % | Durum |
|---|---|---|---|---|---|---|
| asama4a_denetim_H40 | yuzey_cevresel_MPa | 611.46 | 611.55 | -0.092 | -0.02 | tuttu |
| asama4a_denetim_H40 | yuzey_eksenel_MPa | 611.44 | 611.60 | -0.159 | -0.03 | tuttu |
| asama4a_denetim_H40 | merkez_cevresel_MPa | -348.44 | -347.95 | -0.489 | -0.14 | tuttu |
| asama4a_denetim_H40 | merkez_eksenel_MPa | -696.88 | -696.54 | -0.338 | -0.05 | tuttu |
| asama4a_denetim_H40 | uc_yuzey_cevresel_MPa | 582.95 | 592.59 | -9.637 | -1.63 | ölçüt dışı |
| asama4a_denetim_H40 | uc_disa_acilma_um | 3.36 | 3.33 | +0.0300 | +0.90 | tuttu |


### 4b. Uzun silindir, E(T)

| Aşama | Büyüklük | Ansys | Hedef | Fark | Fark % | Durum |
|---|---|---|---|---|---|---|
| asama4b_E_sicakliga_bagli_H40 | yuzey_cevresel_MPa | 565.89 | 565.98 | -0.089 | -0.02 | tuttu |
| asama4b_E_sicakliga_bagli_H40 | yuzey_eksenel_MPa | 563.11 | 563.27 | -0.155 | -0.03 | tuttu |
| asama4b_E_sicakliga_bagli_H40 | merkez_cevresel_MPa | -313.17 | -312.74 | -0.431 | -0.14 | tuttu |
| asama4b_E_sicakliga_bagli_H40 | merkez_eksenel_MPa | -620.15 | -619.85 | -0.295 | -0.05 | tuttu |
| asama4b_E_sicakliga_bagli_H40 | uc_yuzey_cevresel_MPa | 540.60 | 549.52 | -8.923 | -1.62 | ölçüt dışı |
| asama4b_E_sicakliga_bagli_H40 | uc_disa_acilma_um | 3.355 | 3.32 | +0.0354 | +1.06 | tuttu |


### 4c. 10 mm'lik pelet

| Aşama | Büyüklük | Ansys | Hedef | Fark | Fark % | Durum |
|---|---|---|---|---|---|---|
| asama4c_pelet_H5 | yuzey_cevresel_MPa | 530.18 | 530.26 | -0.076 | -0.01 | tuttu |
| asama4c_pelet_H5 | yuzey_eksenel_MPa | 522.88 | 523.10 | -0.218 | -0.04 | tuttu |
| asama4c_pelet_H5 | merkez_cevresel_MPa | -373.27 | -372.92 | -0.345 | -0.09 | tuttu |
| asama4c_pelet_H5 | merkez_eksenel_MPa | -513.97 | -513.63 | -0.342 | -0.07 | tuttu |
| asama4c_pelet_H5 | uc_yuzey_cevresel_MPa | 543.91 | 544.35 | -0.435 | -0.08 | ölçüt dışı |
| asama4c_pelet_H5 | uc_disa_acilma_um | 3.86 | 3.86 | +0.0003 | +0.01 | tuttu |
| asama4c_pelet_H5_E_sabit | yuzey_cevresel_MPa | 573.26 | 573.33 | -0.068 | -0.01 | tuttu |
| asama4c_pelet_H5_E_sabit | yuzey_eksenel_MPa | 567.28 | 567.51 | -0.225 | -0.04 | tuttu |
| asama4c_pelet_H5_E_sabit | merkez_cevresel_MPa | -415.41 | -415.01 | -0.397 | -0.10 | tuttu |
| asama4c_pelet_H5_E_sabit | merkez_eksenel_MPa | -577.87 | -577.49 | -0.381 | -0.07 | tuttu |
| asama4c_pelet_H5_E_sabit | uc_yuzey_cevresel_MPa | 586.51 | 586.98 | -0.471 | -0.08 | ölçüt dışı |
| asama4c_pelet_H5_E_sabit | uc_disa_acilma_um | 3.853 | 3.85 | +0.0034 | +0.09 | tuttu |

### 5. ve 6. aşama: en büyük farklar

| Aşama | Büyüklük | Nokta sayısı | En büyük fark | Tutan |
|---|---|---|---|---|
| asama5a | kilif_disi_C | 8 | 0.005 °C (asama5a_20kW_m) | 8/8 |
| asama5a | kilif_ici_C | 8 | 0.003 °C (asama5a_15kW_m) | 8/8 |
| asama5a | pelet_yuzeyi_C | 8 | 0.004 °C (asama5a_25kW_m) | 8/8 |
| asama5a | merkez_C | 8 | 0.131 °C (asama5a_30kW_m) | 8/8 |
| asama5a | hacim_ortalama_C | 8 | 0.069 °C (asama5a_40kW_m) | 8/8 |
| asama5b | kilif_disi_C | 16 | 0.005 °C (asama5b_yer0.0_20kW_m) | 16/16 |
| asama5b | kilif_ici_C | 16 | 0.003 °C (asama5b_yer0.0_15kW_m) | 16/16 |
| asama5b | pelet_yuzeyi_C | 16 | 0.005 °C (asama5b_yer0.3_15kW_m) | 16/16 |
| asama5b | merkez_C | 16 | 0.144 °C (asama5b_yer0.3_30kW_m) | 16/16 |
| asama5b | hacim_ortalama_C | 16 | 0.058 °C (asama5b_yer0.0_40kW_m) | 16/16 |
| asama6a | pelet_yuzeyi_C | 40 | 0.006 °C (asama6a_34kW_m) | 40/40 |
| asama6a | merkez_C | 40 | 0.133 °C (asama6a_31kW_m) | 40/40 |
| asama6b | yuzey_cevresel_MPa | 25 | 0.047 % (asama6b_4kW_m) | 25/25 |
| asama6b | merkez_cevresel_MPa | 25 | 0.100 % (asama6b_25kW_m) | 25/25 |
| asama6b | uc_disa_acilma_um | 25 | 0.044 % (asama6b_3kW_m) | 25/25 |

## Isı dengesi

| Çözüm | Yol | Bulunan W | Beklenen W | Fark % |
|---|---|---|---|---|
| asama1_04 | tepki sondasi | 200.0000 | 200.00 | -0.0000 |
| asama1_02 | tepki sondasi | 200.0000 | 200.00 | -0.0000 |
| asama1_01 | tepki sondasi | 200.0000 | 200.00 | -0.0000 |
| asama2_04 | tepki sondasi | 200.0000 | 200.00 | -0.0000 |
| asama2_02 | tepki sondasi | 200.0000 | 200.00 | -0.0000 |
| asama2_01 | tepki sondasi | 200.0000 | 200.00 | -0.0000 |
| asama3 | tepki sondasi | 200.0000 | 200.00 | +0.0000 |
| asama3 | tasinim integrali | 200.0000 | 200.00 | -0.0000 |
| asama3_6020 | tepki sondasi | 60.2000 | 60.20 | +0.0000 |
| isil_4a_1 | tepki sondasi | 800.0000 | 800.00 | -0.0000 |
| isil_4a_2 | tepki sondasi | 800.0000 | 800.00 | -0.0000 |
| isil_4a_3 | tepki sondasi | 800.0000 | 800.00 | -0.0000 |
| isil_4a_6020 | tepki sondasi | 240.8000 | 240.80 | +0.0000 |
| isil_4b | tepki sondasi | 800.0000 | 800.00 | -0.0000 |
| isil_4c | tepki sondasi | 100.0000 | 100.00 | -0.0000 |
| isil_4c_Esabit | tepki sondasi | 100.0000 | 100.00 | -0.0000 |

Güç taramalarında her güçte kılıf dışından suya geçen ısı düğüm sıcaklıklarından ayrıca hesaplandı (56 nokta); en büyük fark %0.00000.

## 3B denetim

2B eksenel simetrik sonuç, gerçek 3B modelle yeniden çözüldü: Y ekseni çevresinde 270 derece, 10 mm yükseklik. Isı modeli tam çubuktur (3. aşama, 20 kW/m), gerilme modeli tam boyda pelettir (4c). Malzeme, yük ve yakınsama ölçütü 2B ile aynıdır. Bütün denetimler tuttu.

| Büyüklük | 3B | 2B | Fark | Durum |
|---|---|---|---|---|
| merkez_sicaklik_C | 933.91 | 933.75 | +0.158 | tuttu |
| pelet_yuzeyi_sicaklik_C | 486.33 | 486.33 | -0.001 | tuttu |
| kilif_ici_sicaklik_C | 346.72 | 346.72 | -0.000 | tuttu |
| kilif_disi_sicaklik_C | 319.94 | 319.94 | +0.000 | tuttu |
| disari_cikan_isi_W | 150.00 | 150.00 | -0.000 | tuttu |
| pelet_modeli_disari_cikan_isi_W | 150.00 | 150.00 | -0.000 | tuttu |
| yuzey_cevresel_MPa | 531.19 | 530.18 | +1.003 | tuttu |
| yuzey_eksenel_MPa | 523.08 | 522.88 | +0.194 | tuttu |
| merkez_cevresel_MPa | -374.17 | -373.27 | -0.901 | tuttu |
| merkez_eksenel_MPa | -515.82 | -513.97 | -1.846 | tuttu |
| uc_disa_acilma_um | 3.86 | 3.86 | +0.001 | tuttu |

- Sınır: sıcaklıkta 2 °C, ısıda %0.5, gerilmede ve dışa açılmada %3. Isıda 2B değeri 200 W'ın 270/360 kadarıdır. Tablo `sonuc/dogrulama_3b.csv` içindedir.
- Tam çubukta köşe düğümlerinin hepsinde 2B profiliyle en büyük sıcaklık farkı 0.18 °C'dir. Orta yükseklikte yüzey çevresel gerilmesi çevre boyunca 531.2 ile 531.2 MPa arasındadır.
- Isı modeli 74860 düğüm, 17328 eleman; gerilme modeli 75317 düğüm, 17472 eleman. Hepsi 20 düğümlü altı yüzlü. Isı ve gerilme aynı ağda çözüldü; aktarılan sıcaklıkta en büyük fark 0.0000 °C.
- Kesit, düzgün ağ için bloklara bölündü ve bloklar eksen boyunca uzatıldı; bu, 270 derece döndürmeyle aynı hacmi verir (hacimler betikte denetlendi). Bloklar ortak düğümlüdür. Kontur görüntülerinde blok sınırları ince çizgi olarak seçilebilir.
- Gerilme modelinde y = 5 mm düzleminde eksenel, iki kesit yüzeyinde yüzeye dik yer değiştirme sıfırdır. Çevresel gerilme Y eksenli silindirik sistemde okunur.
- Görüntüler (`gorsel/ansys_3b_*.png`, `gorsel/ansys_2b_*.png`) görünür Mechanical penceresinden `Graphics.ExportImage` ile alındı; logo Ansys'indir, sonradan eklenmedi. Zemin beyaz değil, Mechanical'in varsayılan açık gri zeminidir: beyaz zemin seçilince logo görüntüde çıkmıyor, logo rengi ise Ansys'in genel tercihidir ve değiştirilmedi. Ağ görüntüsündeki renk ölçeği eleman kalitesidir; gaz halkası 0.084 mm kalınlıkta olduğu için kalitesi düşüktür. 3B gerilme görüntüsünde silindirik sistemin oku modelin üstüne binmesin diye başlangıç noktası kendi ekseni boyunca görüntü dışına kaydırıldı; en küçük ve en büyük gerilme aynı kaldı. 2B görüntüler özgün projelerin kopyasından alındı.

## Modelin sınırları

- Taze yakıt: yanma ilerledikçe UO₂ iletkenliği düşer, gaz aralığı kapanır. Etkileri `veri/belirsizlik.csv` içinde Python ile hesaplıdır, Ansys'te modellenmez.
- Isı üretimi pelet içinde düzgün alınır. Gerçekte nötron akısı pelet içinde düşer, yüzey merkezden daha çok ısı üretir; yüzey/merkez oranı 1.04–1.17 varsayılırsa merkez sıcaklığı 5–21 °C azalır.
- Güç eksen boyunca sabit, pelet eksende ortalı.
- Gaz aralığı sonuçtaki en büyük belirsizliktir. 5700 W/(m²·K) 20 kW/m'deki taze yakıt için makuldür ama güçle değişir: 5b modeli 20 kW/m'de merkezi 1017 °C (parçalar yer değiştirmezse) ile 930 °C (soğuk aralığın %30'u kapanırsa) arasında verir; 40 kW/m'de 1909 ve 1739 °C, sabit değerle 1948 °C. %30 eski FRAPCON-3 modelinin taze yakıt değeridir; FRAPCON-4.0 ilk güç yükseltmesi için %5.5 kullanır, bununla merkez 20 kW/m'de 1002 °C olur. Yer değiştirme oranı, pürüzlülük payı (10 µm), yayma katsayıları ve kılıfı içe büzen basınçlar (dışta 15.5, içte 4 MPa) varsayımdır.
- Gaz aralığı modeli Halden IFA-432 ölçümleriyle sınandı (`betik/halden.py`, `veri/halden.csv`; NUREG/CR-6739 Cilt 2, Şekil A.1 ve A.2). %30 yer değiştirmeyle fark 20 kW/m'ye kadar en çok 33 °C'dir. Bu uyum %30'u kanıtlamaz: modelde olmayan etkiler (ısının yüzeye yakın üretilmesi gibi) aynı yönde çalışır. 30 kW/m'de geniş aralıklı çubukta +25, dar aralıklı çubukta +74 °C'dir. Kılıf dış yüzeyi 247 °C varsayıldı; Jens–Lottes kaynama bağıntısı 250–254 °C verir ve model sıcaklıklarını en çok 11 °C yükseltir. Ölçüm iki çubukla sınırlıdır; bu çubuklar PWR çubuğundan kalındır, %10 zenginleştirilmiştir ve merkezleri deliktir. Ansys bu hesaba girmez.
- Gerilme doğrusal elastiktir. Dayanımı aşan değerler gerçekte oluşmaz, peletin çatlayacağını gösterir. Sabit E gerilmeyi yüksek verir: 20 kW/m'de yüzeyde 612 yerine sıcaklığa bağlı E ile 566 MPa. Pelet uzun silindir ve sabit E ile 4.9–6.0 kW/m'de, gerçek boyda ve sıcaklığa bağlı E ile 5.5–6.7 kW/m'de çatlamaya başlar; alt değer MATPRO, üst değer oda sıcaklığı deneyi iledir ve ikisi de ortalama davranıştır, tek tek peletlerde dağılım vardır. Uzun silindir ile 10 mm'lik gerçek pelet de farklıdır (4c).
- Peletteki çatlakların ısı iletimine etkisi ve yanma ilerledikçe kılıfta oluşan oksit tabakası modellenmez.
- Su sıcaklığı 300 °C tek değerdir; çubuk boyunca 277–325 °C arasındaki değişim merkezi −33 ile +36 °C oynatır (`veri/belirsizlik.csv`). Aynı dosyadaki Monte Carlo satırları su sıcaklığını sabit tutar, UO₂ iletkenliğine %8.3 standart sapma verir.
