# SeFaTV — Proje Durum Belgesi

Son güncelleme: 26 Kasım 2026 (Türkiye)
Politika sahibi: Kullanıcı
Durum: Aktif, tüm geliştirmelerde uygulanacak.

## AKILLI VE VERİMLİ GELİŞTİRME POLİTİKASI

Bundan sonraki bütün geliştirmelerde aşağıdaki kuralları kalıcı olarak uygula:

- Yüksek akıl yürütme, kod kalitesi ve mühendislik standartlarını koru.
- Gereksiz araştırma, tekrar, test ve mikro düzeltmelerle zaman kaybetme.
- Oyuncunun veya kullanıcının gerçekten fark edeceği geliştirmelere öncelik ver.
- Küçük değişikliklerde yalnızca ilgili hedefli testleri çalıştır.
- Kapsamlı testleri ana geliştirme aşamalarının sonunda veya ciddi teknik risk oluştuğunda gerçekleştir.
- Daha önce doğrulanmış ve değişmemiş bileşenleri gereksiz yere tekrar test etme.
- Önbellekleri, mevcut test kanıtlarını ve başarılı önceki sonuçları akıllıca kullan.
- Küçük kusurları mümkün olduğunca tek geliştirme paketinde gider.
- Ciddi fayda sağlamayan mükemmelleştirme çalışmalarını durdur.
- Onaylanmış bileşenleri gereksiz yere yeniden geliştirme.
- Güvenlik, performans ve temel işlevlerden taviz verme.
- Geliştirme süresi ile elde edilen kalite kazanımını karşılaştır.
- Sonraki en faydalı geliştirme aşamasını kendin belirle.
- Mevcut görsel onay kurallarını koru.
- Bu politikayı proje durum belgesine kaydet ve sonraki bütün işlemlerde uygula.

Her işlemin sonunda yapılan geliştirmeyi, test sonuçlarını, kalite puanını ve sıradaki işlemi kısa şekilde bildir. Devam et butonunu ekle.

**Temel ilke: Maksimum zekâ, maksimum kalite, minimum gereksiz işlem.**

## Uygulama düzeni

- Her yeni geliştirme oturumunda bu belgeyi esas al; en güncel kanıt ve ilgili önceki kayıtları kullan.
- Test kapsamını değişen bileşenler ve bağımlılık risklerine göre seç. Değişmeyen doğrulanmış bileşenleri sırf yeni sürüm numarası için tekrar sınama. Ana aşama sonunda veya ciddi riskte kapsamlı regresyon testi yap.
- Hata düzeltmelerini ve kullanıcıya fayda sağlayan işleri mümkün olduğunca tek anlamlı pakette birleştir.
- Kalite puanı 10 üzerinden, ilgili aşamanın doğrulanmış işlev, doğruluk, kararlılık, performans ve kullanıcı deneyimi kanıtlarına göre gerekçeli değerlendirme olarak verilir; ölçülmemiş kaliteyi ölçülmüş gibi sunma. Kanıt yetersizse puan geçici veya henüz ölçülmedi olarak işaretlenir. Kalite puanı PASS ya da kullanıcı kabulü yerine geçmez.
- Kırmızı Bülten kuralı aynen yürürlükte: gerçek uygulama PASS ve açık kullanıcı kabulü olmadan Kırmızı Bülten yok. Görsel onay, 0 TL zorunlu servis gideri, ortak HTML önceliği ve onaylanmış kodu koruma kuralları değişmez.
- Sadece belge değişikliklerinde belge içeriğini ve değişiklik kapsamını kontrol et; çalışma kodunu yeniden test etme.

## Güncel durum — 26 Kasım 2026

| Bileşen | Durum | Kanıt |
|---|---|---|
| 0.26 gerçek TV (Bir Gün TV) | Kullanıcı görüntü ve ses PASS | https://sedathut-sys.github.io/sefaxtv/live-tv-test/ ; 0.26 dalı research/TEST_KULLANICI_026_GERCEK_TV.md |
| 0.28 akıllı HLS izleyici | Otomatik PASS; ayrı geliştirme dalı | https://github.com/sedathut-sys/sefaxtv/actions/runs/45882873337 ; 30.2988 sn, 757 kare |
| 0.30 yerel dublaj motoru | 8/8 teknik eşikler PASS; 7 sentetik + 1 arşiv insan konuşması | https://github.com/sedathut-sys/sefaxtv/actions/runs/45885170590 ; Whisper Small.en, OPUS-MT, Piper Fahrettin; RTF .5015 |
| 0.31 kontrollü gerçek zamanlı HLS dublaj | Otomatik PASS; 4/4 dublaj, kasıtlı gecikmede orijinal ses, 21.333 ms akış zaman damgası farkı | https://github.com/sedathut-sys/sefaxtv/actions/runs/45886230299 |
| 0.32 harici kaynak | HTTP 404; canlı dublaj testi başlamadı | https://github.com/sedathut-sys/sefaxtv/actions/runs/45886717311 |
| 0.33 yerel HLS paketi | Hedefli paket PASS; harici gerçek yayın doğrulanmadı | https://github.com/sedathut-sys/sefaxtv/actions/runs/45887331592 |
| 0.34 izinli tarayıcı sekmesi yaklaşımı | Düzeltilen bütünleşik otomatik test PASS; 3/3 dublaj, tarayıcı oynatma ve durdurma PASS, paket hazır | https://github.com/sedathut-sys/sefaxtv/actions/runs/45889341247 |

0.30 ses doğallığı kullanıcı kabulü yok. 0.31 senkron altyapısı geçici 8/10; gerçek kullanıcı gecikmesi ve dudak senkronu ölçülmedi. 0.34 test kontrollü canvas/ses MediaStream üzerinden yapılır, gerçek ekran paylaşımı izin penceresi ve canlı TV ayrı kullanıcı testi gerektirir. 0.34 teknik prototip geçici 8/10; 3/3 kontrollü dublaj; alım-yayın süreleri 5.35665/5.14595/5.04026 sn; en büyük kayıt geçiş boşluğu 9.7 ms. Gerçek yayın, ses doğallığı, Windows fiziksel cihaz ve kullanıcı gecikmesi henüz doğrulanmadı. Windows paketi Python 3.11 ve FFmpeg/ffprobe PATH gerektirir; ilk çalıştırmada model indirmeleri. Ana uygulama ve 0.26 kullanıcı sayfası değişmedi. Kırmızı Bülten yok.

Kullanıcı test paketi: https://github.com/sedathut-sys/sefaxtv/actions/runs/45889341247/artifacts/15151560024 (253242 byte; 3 Aralık 2026 20:15 UTC son kullanım). Kontrollü kanıt: https://github.com/sedathut-sys/sefaxtv/actions/runs/45889341247/artifacts/15150629285 . İlk test CSP EvalError nedeniyle FAIL; uygulama güvenliği değişmeden test kodu düzeltildi. Sıradaki iş: kullanıcının izinli gerçek İngilizce yayın sekmesiyle Windows testini ve görüntü/ses/çeviri/gecikme geri bildirimini değerlendir; sadece gerekli arızaları gider. Gerçek yayın ve açık kabul olmadan Kırmızı Bülten yok.

## 0.35 Windows kurulum düzeltmesi
# 0.35 — Windows otomatik başlatıcı
0.34 bütünleşik kontrollü test PASS (45889341247); kullanıcı cihazında 26 Kasım 2026 ekran görüntüsü: No suitable Python runtime found. Kullanıcı gerçek Python 3.11 olmadan BASLAT başlattı, index.html elle açıldı; sunucu başlamadı. Bu bir kurulum FAIL, gerçek TV dublaj sonucu yok. 0.35 yalnız BASLAT.cmd değiştirir, dublaj/TV kodu aynen korunur. Python 3.11 x64 ve FFmpeg/ffprobe/libx264 gerçekten çalıştırılarak kontrol edilir; eksikse WinGet exact paketleri Python.Python.3.11 ve Gyan.FFmpeg kullanıcı kapsamında yüklenir, PATH bu süreç için yenilenir. Mevcut doğru araçlar yeniden kurulmaz. .venv311 izole ortamı, pip check ve model kütüphaneleri/sürüm doğrulaması, gerektiğinde CPU torch ve requirements kurulumu. Normal başlatma local.py; index elle açılmaz. WinGet yoksa App Installer gerekir; kurulum izinleri, internet veya Windows uyumluluğu sorununda durur ve hata gösterir. 64-bit Windows; 3.11 uyumluluk için korunur, güvenlik güncel Python sürümüne geçiş ayrı aşama. Lisanslar WinGet ile kabul edilir. İlk çalıştırmada büyük model indirmeleri ve yeterli disk gerekir. Kullanıcı onaylı izinli sekme testi halen gerekli. Windows CI yalnız önceden sağlanan araçları --check-only ile kontrol eder; eksik sistemde gerçek WinGet kurulumu ve ilk model başlatma henüz doğrulanmaz. Kırmızı Bülten yok.

Sıradaki iş: yeni başlatıcıyla gerçek Windows ilk kurulumunu ve yerel sayfa açılışını doğrula; kullanıcı için uygun izinli İngilizce canlı yayın seç. Önceki 0.34 dublaj bütünleşik testini tekrar etme.

## 0.36 — ayrı akıllı TV oynatıcı dalı (5 Aralık 2026)
Dal: lab/sefaxtv-player-v036, kod commit 0087ca4381fe4251472b22d10c37ed701cdb1dbb. 0.28 viewer job 140126273483 PASS; dublaj işi ayrı FAIL. Yeni pilot036 ve hedefli workflow dışında önceki kod değiştirilmedi. İki sınırlı yeniden bağlantı (1,5/4 sn), 8 sn kare durması ve 22 sn ilk kare sınırı, duraklatma/manual bekleme, eski olayların reddi ve tek aktif driver, 401/403/404/410/429/451 durumunda otomatik tekrar yok, HLS ekran boyutu kalite sınırı. Node controller ve JS sözdizimi PASS; npm ve HLS bundle PASS. Yerel gerçek tarayıcı HLS 503→kare ilerlemesi ve 429 durma testi iş akışı henüz tamamlanmadı: https://github.com/sedathut-sys/sefaxtv/actions/runs/47557968347 . Tek kaliteli fixture ABR seviye değişimini ölçmez; gerçek yayın tekrar denenmedi, çok kanallı katalog/Android testi yok. Ana dal, 0.26 sayfası ve Codex 0.35 dublaj dosyaları korunur. Kırmızı Bülten yok. Sıradaki iş: hedefli tarayıcı sonucunu incele; sonra çok kaliteli yerel HLS ile ağ koşullarına göre ABR geçişi ve toparlanma ölçümü, gerekirse küçük düzeltme. Kullanıcıdan yeni test istenmez.

## 0.36 tamamlanan hedefli test
# 0.37 — Adaptif kalite ölçümü
0.36 run 47557968347, job 145792463978 PASS: 503 ardından ikinci istekte gerçek oynatma, 60 kare, 2.4332 sn, 2.4 medya saniyesi, tek video, 429 tek istek. Kanıt artifact 15947829472.
0.37 ayrı dalda HLS.js ABR algoritması ve 0.36 controller korunur. Oynatma kanıtına mevcut ileri tampon saniyesi ve HLS tahmini bant genişliği kb/sn eklenir; tahmin gerçek internet hız testi değildir. Yerel üç çözünürlüklü fixture 90p/180p/360p, segmentler 2 sn, hareketli canlı playlist, bağlantı 5 Mbps → 320 kbps → 5 Mbps. Hedef gerçek kare ilerlemesi 360p→90p→360p, tek video, yeniden bağlanmadan; test sonucu henüz yok. İstek zamanları, kare örnekleri, durum ve ekran görüntüsü kanıt olarak saklanır. Bu koşullar gerçek yayın/Android performansı veya sıfır takılma garantisi değildir. Ana dal ve 0.35 Codex dosyaları değişmez. Yeni AI bağımlılığı veya zorunlu servis gideri yok. Kırmızı Bülten yok.

Sıradaki iş: 0.37 gerçek tarayıcı kanıtını değerlendir; gerekiyorsa yalnız ABR ayarını düzelt.

## 0.37 doğrulanmış sonuç ve 0.38 geliştirmesi (5 Aralık 2026)
# 0.38 — Son seçilen kanal önceliği
0.37 ABR PASS: run 47558430297 job 145793907026, artifact 15949275280. 360p/60 kare → 90p/59 kare → 360p/809 kare (son örnek 32.4321 sn, 32.36 medya sn); 5 Mbps→320 kbps→5 Mbps kontrollü ağ. Yeniden bağlantı yok. 0.38 yeni ChannelSwitcher ilk seçimi hemen başlatır, aktif kanal değişiminde eski driver ve yeniden denemeyi hemen kapatır, 150 ms seçim birleştirme penceresinden sonra yalnız son kanalı açar; aynı kanal aktifken tekrar seçmek yeniden yüklemez, durdurma bekleyen seçimi iptal eder. Önceki controller, HLS ve ABR kodu korunur. 50 ms UI tick; ön yükleme/paralel video yok. Üç yerel test kanalıyla A→B→C (B hiç istek almamalı), tekrar C, iptal edilen B, gerçek B, eski kanal istekleri ve tek video, seçimden gerçek kare ilerlemesi kanıtına süre (8 sn üst sınır). Bu ilk kare gecikmesi veya gerçek yayın hız artışı garantisi değildir. Gerçek kullanıcı sayfasında yalnız önceki Bir Gün TV kaynağı vardır; çok kanallı izinli katalog sonraki aşamadır. Android ve gerçek yayın performansı doğrulanmadı. CI henüz tamamlanmadı. Dublaj dalı/ana dal değişmedi. Kırmızı Bülten yok.

Sıradaki iş: 0.38 hedefli sonucu değerlendir; sonra izinli kanal kataloğu ve favoriler altyapısı.

## 0.38 doğrulaması ve 0.39 geliştirmesi (5 Aralık 2026)
# 0.39 — Kanal kataloğu ve yerel favoriler
0.38 run 47558834632 job 145795158560 PASS, artifact 15948144809. A 1081 ms, C 1176.4 ms, B 998.5 ms; ortalama 1085.3 ms seçimden gerçek kare kanıtına. Ara B isteği yok, tek video. 0.39 ayrı dal: statik incelenmiş kaynak listesi (Bir Gün TV; daha önce kullanıcı görüntü/ses PASS, güncel erişim ve yeniden yayın izni ayrıca doğrulanmadı). Eski imzalı LAB katalog değişmez ve gerçek kanal diye sunulmaz. Türkçe ve aksansız isim/kategori arama, yerel favoriler, bilinmeyen/bozuk saklama verisi reddi, storage kapalıysa oturum içi kullanım, favori filtresi, seçili kanal işareti. Arama/favori ağ isteği yapmaz; yalnız kullanıcı kanal seçimi eski ChannelSwitcher üzerinden açılır. Mobil ekran düzeni bağımsız prototip, görsel onay yok. Gerçek kanal sayısı 1; 3 kurmaca test kaydı yalnız UI testinde. Yeni yayın adresleri uydurulmaz, erişim kısıtları atlanmaz. Oynatıcı controller/HLS ve dublaj kodu korunur. Test sonucu henüz yok. Zorunlu servis maliyeti 0 TL. Kırmızı Bülten yok.

Sıradaki iş: 0.39 test kanıtını değerlendir; resmi/izinli yayın adaylarını doğrulanabilir kanıtlarla katalog genişletme aşamasına hazırla.

## 0.39 doğrulaması ve 0.40 geliştirmesi
# 0.40 — Resmî yayıncı bağlantıları (5 Aralık 2026)
0.39 run 47559510598 job 145797268670 PASS, artifact 15949121537; 1 gerçek kaynak listesi, 3 kurmaca test kaydı, favori reload, 390 px taşma yok, dış istek engellendi.
0.40 katalog 5 kayıt: önceki Bir Gün TV HLS yalnız LAB olarak korunur (önceki görüntü/ses PASS, güncel doğrudan kullanım izni doğrulanmadı); 4 yeni resmî yayıncı sayfası, uygulama içinde yeniden iletim yok:
- TRT Haber: https://www.trthaber.com/canli-yayin-izle.html ; koşullar https://www.trt.net.tr/kurumsal/kullanim-kosullari
- Al Jazeera English: https://www.aljazeera.com/video/live
- Euronews English: https://www.euronews.com/live ; koşullar https://tr.euronews.com/terms-and-conditions
- NASA Live: https://www.nasa.gov/live/ ; medya rehberi https://www.nasa.gov/nasa-brand-center/images-and-media/ ; etkinlik yayını, 7/24 konuşma garantisi yok.
Resmî canlı sayfalar web araştırmasında bulunmuştur. Bu, medya oynatıldığı veya yeniden yayın/dublaj hakkı olduğu anlamına gelmez. Yeni kayıtlar yalnız normal bağlantı ile yayıncının sayfasını yeni sekmede açar (noopener noreferrer); HLS URL veya iframe yok. Erişim kısıtlarına müdahale edilmez. Dil araması, mevcut favori anahtarı, tek yerel oynatıcı ve tıklama öncesi ağ isteği yok. Testte yeni sekme istekleri yerel sahte HTML ile karşılanır; gerçek yayıncıya CI isteği yok. Doğrudan oynatma sayısı artırılmadı, güncel gerçek yayın oynatma ölçülmedi. Ana dal/dublaj motoru değişmez. Kırmızı Bülten yok. Zorunlu servis maliyeti 0 TL. Sıradaki iş: sonuçları doğrula; açıkça desteklenen resmî embed seçeneklerini tek tek değerlendir, izin ve gerçek kare kanıtı olmadan doğrudan kaynak ekleme.


## 0.40 doğrulaması ve 0.41 geliştirmesi
# 0.41 — Resmî gömme yöntemi, deneysel adaylar (5 Aralık 2026)
0.40 run 47561125749 job 145802402715 PASS: 5 katalog kaydı, 4 yerel karşılanan resmî yönlendirme, favoriler korunmuş, mobil taşma yok; gerçek yayın oynatma kanıtı değil.
Kaynak araştırması: YouTube resmî gömme kılavuzu https://support.google.com/youtube/answer/171780 ve https://developers.google.com/youtube/player_parameters ; referrer/minimum boyut/standart kontrol kuralları https://developers.google.com/youtube/terms/required-minimum-functionality ; ses/video ayırma veya değiştirme yasakları https://developers.google.com/youtube/terms/developer-policies . Yayıncı kaynağı France 24 doğrulanmış kanal https://www.youtube.com/@France24_en (24/7 yayını listeleniyor); belirli aday https://www.youtube.com/watch?v=HvZt-nh9sGg (27 Mayıs 2026 yayını, şu an canlı olup olmadığı bilinmiyor). NASA doğrulanmış kanal yayını https://www.youtube.com/watch?v=ROboUHfPUrU (22 Ekim 2026, ISS kamera; kayıtlı görüntüye geçebilir), resmi https://www.nasa.gov/live/ . Web üzerinden oEmbed doğrulanamadı; adayların tekil gömme izni veya aktif canlı durumu kesin değil. Bunlar yalnız deneysel seçim olarak etiketlenir, sağlayıcının kısıtları uygulanır; güncel canlı oynatma PASS yok.
7 kayıt (önceki 5 ve 2 aday). Sadece kullanıcı seçimiyle allowlist URL'de standart iframe; autoplay kapalı; görünür kontroller, min 200x200, referrer strict-origin-when-cross-origin; ses/görüntü çıkarma yok, dublaj kapalı. Manuel Play; iframe yüklenmesi başarı kanıtı sayılmaz, sağlayıcı engellerse resmi sayfa bağlantısı var. Tek aktif oynatıcı, aynı seçim tekrar yüklemez, stop/kanal değişimi/sekme gizleme iframe'i kaldırır. CI yerel karşılanan iframe ile yaşam döngüsünü test eder; ayrı tek istek/adaya resmi oEmbed metadata kontrolü; metadata canlı/oynatma kanıtı değildir. Gerçek dış yayın, video karesi veya ses testi yapılmadı. Ana/dublaj dalı değişmedi. Yeni zorunlu ücret yok. Kırmızı Bülten yok.

Sıradaki iş: hedefli test ve oEmbed sonuçlarını incele; aday doğrulanmazsa resmî bağlantı olarak tut, gerçek yayın oynatma kanıtını tek izinli kaynakta ölç.

## 0.41 hata ve 0.42 bütünleşik prototip (5 Aralık 2026)
# SefaXTV 0.42 — Bağımsız bütünleşik TV prototipi
0.41 CI 47561678336 job 145804142967 FAIL: strict mode locator collision at test_embed.py line 33; Node PASS, oEmbed skipped. 0.42 corrects test selectors only; provider player not changed. 0.40 PASS recorded previously. Standard provider API reference https://developers.google.com/youtube/iframe_api_reference ; NASA https://www.nasa.gov/live/ ; France 24 official https://www.youtube.com/channel/UCQfwfsi5VrQ8yKZ-UWmAEFg . Candidate IDs retained without claiming current live status. One official oEmbed request per candidate, only first author-matched eligible candidate gets single standard IFrame API playback attempt. PLAYBACK_PASS requires five consecutive playing samples and >=2.5 s media progress over >=3 s; does not establish live status, actual decoded frames or audible sound. Provider error, rate limiting or no evidence = UNVERIFIED; no bypass, retries or extraction. Test harness independent of production iframe, not an application playback PASS. CI separate provider job from local package. Package includes previously validated player, ABR, switching, catalog, local favorites, provider links and two clearly marked candidates. Existing HLS is LAB only; dublaj absent. Windows extract folder and run BASLAT.cmd with existing Python 3 or python START.py; browser opens loopback only; Ctrl+C closes server. No AI dependencies/new model/mandatory service cost. Package tested with local asset allowlist, not physical Windows or Android. CI status pending; no Kırmızı Bülten. Main and Codex 0.35 unchanged.
Sıradaki iş: yerel paket ve dış sağlayıcı sonuçlarını ayrı değerlendir; doğrulanmayan embed adaylarını bağlantı olarak tut. Codex yerel optimizasyon emri ertelendi; 6/6 kontrollü dublaj, 0/6 gerçek zaman eşiği; sıcak model aşama süreleriyle darboğaz ölçümü sonraki Codex işi.

## 0.42 sonuçları ve 0.43 düzeltmesi
# 0.43 — Güvenilir paket ve sağlayıcı kısıtları
0.42 run 47568399119 local-package job 145825357813 PASS; artifact 15952344423 250946 bayt. Provider job 145825358092 FAIL: iki adayın oEmbed metadata ve yayıncı eşleşmesi başarılı; France 24 HvZt-nh9sGg gerçek oynatma API 150, medya 0; NASA ROboUHfPUrU denenmedi. YouTube belgeleri https://developers.google.com/youtube/iframe_api_reference (101/150 sahibi gömülü oynatmaya izin vermiyor). France 24 artık yalnız resmi bağlantı; aynı favori ID korunur. Engelli aday tekrar denenmez. NASA için 0.42 metadata kanıtıyla tek gerçek sağlayıcı API testi, canlı/duyulur ses/çözülen kare kanıtı değil; sonuç bilinmiyor. No bypass/extraction/dubbing. 0.42 rastgele port her başlatmada farklı browser origin oluşturur; localStorage favorileri farklı originlerde kalır. 0.43 sabit 127.0.0.1:18742; port doluysa açık hata, otomatik farklı porta geçiş yok; Windows exclusive bind, loopback, allowlist/Host denetimi korunur. Önceki rastgele port favorileri otomatik taşınmaz; aynı tarayıcı profili ve yeni sabit origin içinde gelecekteki favoriler korunur. Paket testinde iki gerçek sunucu başlatma, port çakışması, Host reddi, favoriler, engelli France 24 bağlantısı ve NASA yerel iframe yaşam döngüsü. Yerel paket ve sağlayıcı işi ayrı. Fiziksel Windows/Android ve canlı dış yayın henüz doğrulanmadı. Ana dal ve Codex dublaj kodu değişmedi. 0 TL zorunlu servis, Kırmızı Bülten yok. Çıkar ve mevcut Python 3 ile BASLAT.cmd veya python START.py; Ctrl+C ile kapat. --no-browser otomasyon için.
Sıradaki iş: NASA sonucuna göre adayın durumu; paket ve sabit origin testini değerlendir; dublaj için ertelenen Codex emrini koru.

## 0.43 sonuçları ve 0.44 geliştirmesi
# 0.44 — Oynatıcı temizliği ve dublaj gecikme koruması
0.43 run 47569297948 local-package 145828184398 PASS, artifact 15953382972 (249201 byte), sabit port/favori yeniden başlatma/çift başlatma/Host denetimi PASS. Provider 145828184082 NASA ROboUHfPUrU error 150, media=0, FAIL/unverified; France 24 de 0.42'de 150. Her iki sağlayıcı artık resmi bağlantı; kimlikler ve favoriler korunur. 7 kayıt: 6 dış bağlantı, 1 tarihi LAB HLS; aktif embed yok. 0.44 paketinden kullanılmayan iframe driver çıkarılır; kaynak dosyası tarihsel olarak korunur. Tek oynatıcı, sabit port 18742, arama ve favori korunur; yalnız ilgili katalog/route/paket testi. Gerçek yayın tekrar denenmez.
Dublaj: kullanıcı Codex raporu 6/6 kontrollü çıktı, 0/6 RTF<=1; 6.4 sn parça 7.39 sn en iyi, 134.35 sn en kötü (soğuk başlangıç etkisi), RSS 1530.4 MiB. Yerel dosyalar görülemedi. GitHub 0.35 pilot034/local.py Worker.run çağrısı senkron, süre geçse bile orijinal yayının yayınlanması bekler; pilot033/select ayrı önceki yaklaşım. Yeni pilot044/deadline_guard.py tek AI işi, bekleyen AI kuyruğu yok, hazır orijinal parça için son süreye kadar iş+doğrulama; süre aşımında orijinal, iş meşgulse anında orijinal, geç özel sonuç yayımlanmaz, iş bitince sonraki parçada tekrar dublaj denenebilir. İş iptal edilemez; kapanış özel dosyalar silinmeden bekler. Dışarıdan sıra ile çağrılması ve hazır orijinal girdi gereklidir; FFmpeg hazırlığı/gerçek yayın tamponu bu ölçüm kapsamı dışı. Bu yeni bağımsız modül henüz pilot034 veya Codex yerel koduna entegre edilmedi. Sentetik gecikme/hata/başarı testi model hızının kanıtı değildir. Codex ertelenen emir: sıcak model aşama darboğazı, model tekrar yükleme, gereksiz FFmpeg, thread ayarı; aynı 3 örnek, RTF<1 hedefi 0.7, kalite korunarak ölçüm, yeni model yok, timeout artışı yok. Ana/dublaj dalı değişmez. Fiziksel Windows/Android/gerçek dublaj PASS yok. 0 TL zorunlu servis, Kırmızı Bülten yok.

Sıradaki iş: 0.44 yerel paket ve deadline guard kanıtı; sonra Codex sıcak model performans emri ve kullanıcı yerel değişikliklerini koruyarak entegrasyon.

## 0.44 doğrulaması ve 0.45 performans deneyi (6 Aralık 2026)
# 0.45 — Dünya TV tekniklerinin ilk uyarlaması
0.44 run 47570333271 job 145831461160 PASS, artifact 15954216387; DeadlineGuard sentetik 150.23 ms fallback, busy 0.15 ms, late result ignored/recovered. Oynatıcı/ana/Codex 0.35 dalları korunur. 0.45 ayrı dublaj dalı.
DünyaTV kaynak commit 453c90cb3f3da1194699f6c7b8fe283a987064bb: docs/36-V1.8.1-KONUSMA-GUVENILIRLIGI.md 220 segment, ortalama ses 2.49s ASR1.63s queue0.11s MT0.10s; scripts/persistent_asr_worker.py base.en CPU INT8, iki thread; scripts/translation_worker.py CTranslate2 CPU INT8 beam2; docs/07-V1.2-AI-PCM-TAP.md ayrı audio-only LibVLC kolu 16k mono. Eski ölçüm SefaXTV performansı değildir. SefaXTV zaten kalıcı small.en ve INT8 ASR, Piper; yeniden kurma yok. 0.45 pilot045/pcm_input.py yetkili yerel TS içinden doğrudan mono16k PCM alır, video çözmez/kodlamaz, WAV ara dosyası yok, 6.5 sn üstü reddedilir; asr_array float32 Whisper girdi adaptörü. Gerçek FFmpeg testi 4.8 sn kontrollü TS, PCM aynı 16k WAV referansıyla byte eşitliği; uzun girdi reddi. Bu yalnız TS hazır olduktan sonraki ses çıkarımıdır; mevcut WebM->TS video dönüşümü kaldırılmış değildir. CTranslate2 INT8 aday aynı mevcut HF Marian modelini yerel snapshot üzerinden ayrı dizine dönüştürür; HF offline, yeni model indirme yok, ayrı süreçlerde Torch beam4, CT2 beam4 ve beam2, warmup ayrı, 6 sabit metin, sonuç ve medyan, model dosya boyutu; gerçek kalite insan incelemesi gerektirir. Dönüşüm ek disk/CPU kullanır, en az 512 MiB veya kaynak boyutunun 2 katı boş alan gerekir; mevcut model/dizin silinmez; yalnız açıkça çalıştırılır. Kod dokümanı https://opennmt.net/CTranslate2/guides/transformers.html (HF özel EOS token korunur). CI gerçek FFmpeg + sahte tokenizer/translator sözleşmesi ve sözdizimi; model dönüşümü/inference, CPU/RAM, gerçek canlı senkron, tarayıcı içi ve Android inference henüz ölçülmedi. Python modülü yerel motor adayı, Android/WASM native runtime hazır değil. DeadlineGuard henüz gerçek motora bağlı değil. 0.45 hiçbir mevcut üretim dosyasına dokunmaz. Lisans değerlendirmesi ayrı; DFKI ses modeli aktarılmaz. Kırmızı Bülten yok.
Yerel isteğe bağlı: mevcut Python ortamı ile python pilot045/benchmark_mt.py --model-dir "MEVCUT_HF_SNAPSHOT" --ct2-dir "YENI_DIZIN" --report "YENI_RAPOR.json". Kullanıcının Codex yerel değişiklikleri üzerine yazılmaz. Sıradaki iş: CI sonuçları, ertelenen Codex emri ile aynı örneklerde sıcak aşama ölçümü; aday yalnız doğruluk ve gerçek süre kazanımı kanıtıyla entegre edilir.


## 0.45 doğrulaması ve 0.46 geliştirmesi
# 0.46 — Ortak PCM konuşma bölme çekirdeği
0.45 run 47624957480 job 146004219282 PASS: 4.8213125 sn, 154282 bayt 16k mono PCM, 0.091061673 sn FFmpeg ses çıkarımı CI, referans WAV ile byte eşit; mock tokenizer sözleşmesi PASS, gerçek MT inference ölçülmedi.
DünyaTV 453c90cb3f3da1194699f6c7b8fe283a987064bb src/DunyaTV.Mini.App/Media/SpeechSegmentDetector.cs dengeli profil: 20ms frame, 220ms preroll, 60ms başlangıç, 360ms sessizlik, 4s tercih/120ms doğal duraklama, 5.6s maksimum, 140ms son sessizlik, minimum500ms. 0.46 aynı enerji tabanlı fikir saf JS Int16Array, 16k mono hazır PCM (kaynak/izin ve resampling dışarıda), sabit sınırlı tampon, push en çok1sn, sonuçlar örnek başlangıç/bitiş/zamanı ve generation/id. Üretilmiş segmenti tekrar ön tampona almaz; sürekli konuşma sınırında kesintisiz örnek devamı. Son kısmi 20ms frame finish'te atılır, kısa sesler atlanabilir; enerji eşiği müzik/gürültü ile gerçek konuşmayı ayıramaz. Bu bir konuşma tanıma/VAD kalite kanıtı değildir; mevcut model VAD/ASR güvenlik kontrolleri korunmalı. Timestamps örnek sayacı, gerçek video PTS eşleme henüz yok. Node ve Chromium/Firefox/WebKit üzerinde aynı sentetik PCM testleri, sessizlik, preroll, doğal pause, max split, bitiş, overlap/gap, keyfi paket boyu ve reset. Fiziksel Android, mikrofon/capture, 44.1/48k resampling, gerçek konuşma kalitesi ve gerçek dublaj performansı doğrulanmadı. JS çekirdek tarayıcı/WebView ortak kullanım adayı; Android native inference/PCM köprüsü henüz yok. Hiçbir eski üretim kodu değişmedi. Model download yok, yeni ücret yok, Kırmızı Bülten yok. 0.44 DeadlineGuard ve 0.45 PCM/MT adayları henüz motorla entegre değil. Öncelik yerel sıcak model benchmark ve mevcut doğruluk korunarak entegrasyon; eski Codex emri korunur.
Sıradaki iş: hedefli test kanıtı; yerel sıcak model performans karşılaştırması ve ortak PCM zaman çizelgesi adaptasyonu.