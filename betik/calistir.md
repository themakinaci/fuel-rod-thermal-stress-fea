# Çalışma sırası

Klasörün yolu yalnız `betik/ayar.py` içindeki `KOK` değişkenindedir ve dosyanın yerinden bulunur; Ansys betikleri aynı yolu `YAKIT_KOK` ortam değişkeninden okur.

1. Sanal ortam: `python -m venv .venv`, sonra `.venv\Scripts\python -m pip install numpy scipy pandas matplotlib psutil`
2. `.venv\Scripts\python betik/calistir.py`: geometri ve bütün Ansys çözümleri. Tek iş için adı yazılır: `geo`, `P10` (1. ve 2. aşama), `C10` (3, 5a, 5b, 6a), `P40` (4a, 4b), `P5` (4c, 6b). `P40` ve `P5`, `C10`'un bulduğu yüzey sıcaklığını kullanır. İşler sırayla koşar; öğrenci lisansı iki Ansys işini aynı anda kaldırmıyor.
3. `.venv\Scripts\python betik/goruntu3b.py`: 2B sonucun döndürülmüş iki görüntüsü (isteğe bağlı, README'de kullanılmaz).
4. `.venv\Scripts\python betik/isle.py`: `sonuc/*.csv`, hedef karşılaştırması, model denetimi.
5. `.venv\Scripts\python betik/grafik56.py`: 5. ve 6. aşamanın görüntüleri.
6. 3B denetim: `.venv\Scripts\python betik/calistir_3b.py` (geometri ve iki 3B çözüm), `betik/goruntu_logolu.py` (Mechanical görünür pencerede açılır, beş logolu görüntü), `betik/dogrulama_3b.py` (`sonuc/dogrulama_3b.csv`). `C10` ve `P5` çözülmüş olmalıdır.
7. `.venv\Scripts\python betik/grafik.py`: README'deki beş grafik. `betik/video.py`: canlandırma (ffmpeg gerekir). İkisi `sonuc/` dosyalarını okur, Ansys gerekmez.

| Dosya | Görevi |
|---|---|
| `ayar.py` | yol, süre sınırı, iletişim penceresi algılama, yalnız kendi başlattığı süreci kapatma |
| `calistir.py`, `calistir_3b.py` | Ansys işlerini sırayla koşar |
| `geometri.py` | SpaceClaim: dört geometri |
| `proje.wbjn` | Workbench: malzemeler, 2B ayarı, Mechanical'i açma |
| `mech.py` | Mechanical: ağ, sınır koşulları, çözüm, düğüm çıktısı, görüntüler |
| `geometri_3b.py`, `proje_3b.wbjn`, `mech_3b.py` | 3B denetim modelleri |
| `goruntu_3b.wbjn`, `goruntu_mech.py` | çözülmüş projeyi görünür pencerede açıp görüntü alma; Ansys tercihleri değiştirilmez |
| `isle.py`, `dogrulama_3b.py` | düğüm çıktısından `sonuc/*.csv`, hedef ve 2B–3B karşılaştırması |
| `goruntu_logolu.py`, `goruntu3b.py`, `grafik56.py`, `grafik.py`, `video.py` | görüntüler, grafikler, canlandırma |
| `elle_cozum.py`, `gerilme_ek.py`, `canlandirma.py`, `aralik.py`, `belirsizlik.py`, `halden.py` | hedefleri üreten betikler; Ansys gerekmez |

Ansys proje dosyaları `is/` klasöründedir, depoda yoktur.
