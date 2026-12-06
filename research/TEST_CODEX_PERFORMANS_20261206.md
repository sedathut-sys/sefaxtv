# Codex yerel performans raporu — 6 Aralık 2026

Kaynak: kullanıcının sohbet içinde ilettiği Codex raporu. D:\SefaXTV dosyaları, ham ölçümler, model cache ve aday kod bu oturumda doğrudan incelenmedi. Bu kayıt bağımsız doğrulama, build veya Kırmızı Bülten değildir.

- Yerel üretim motoru ve mevcut model önbelleği korunmuş. Rapor edilen deney: TESTLER/v048-performans-20261206; PROJE_DURUMU.md ve KURULUM_RAPORU.md güncellenmiş.
- Ana darboğaz ASR. PCM tek başına bir FFmpeg çağrısını kaldırmasına rağmen medyan RTF %3,7 artmış.
- PCM + 3 ASR thread + mevcut Marian modelinden offline INT8 adayı: medyan 6,94 → 4,84 sn (%30,3 azalma); MT 1,95 → 0,30 sn; süreç CPU 37,88 → 36,14 CPU-sn; ortalama CPU %47,9 → %65,1; örneklenen tepe RAM 1538 → 1055 MiB; deney disk farkı 246,24 MB.
- 15 sıcak koşu ASR metni ve medya 15/15 PASS. INT8 metin birebir 2/3, rapora göre anlam 3/3. RTF .727/.760/.756; 3/3 <1, 0/3 <=.7. Model tekrar yükleme yok; kontrollü geç ses fallback başarılı.
- Build yok. Gerçek yayın senkronu, işitsel kalite ve mobil/tarayıcı cihaz performansı doğrulanmadı. Aday ayrı tutulmuş.
- 0.55 GitHub ZIP önceki model motorunu kullanır; yerel optimize adayı içermez. Sıradaki iş: Codex'te ayrı yeni klasörde 0.55 kayan yayın altyapısı ile yerel adayın motor sözleşmesini birleştir, mevcut model/cache/üretim koduna dokunma. Ölçümü koru; gerçek izinli yayın ya da sahip olunan konuşmalı medya ile dublaj/orijinal oranı, medya saati, uçtan uca gecikme, işitsel kalite ve hata/stop kontrolü. Yeni model indirme yok; 0.70 uğruna kalite düşürme veya süre sınırı artırma yok. Başarı sonrası yalnız ayrı test paketi. Zorunlu servis 0 TL.
