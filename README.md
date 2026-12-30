# LocalRadar (Arşiv) — Yemek Atlası taşındı

**Güncel proje:** [cisey/yemek](https://github.com/cisey/yemek) · [Yemek Atlası](https://cisey.github.io/yemek/).

Bu depo artık güncellenmeyecek. Eski HTML bağlantıları güncel adrese yönlendirilir. Kaynak dosyaları ve Git geçmişi korunur; bu depodan yeni mekân verisi yayımlanmaz. Masaüstü tarama programı ayrı depodadır: [cisey/local-radar](https://github.com/cisey/local-radar).

---

## Tarihsel proje açıklaması (arşiv öncesi)

# 🌐 Lezzet Atlası · Canlı Rehberler

**Kod lisansı:** [MIT](LICENSE), yalnızca `cisey` tarafından yazılan özgün kodu kapsar. Mekân kayıtları, puan ve yorum verileri, harita, sınır, görsel ve üçüncü taraf içerikler kendi kaynak koşullarına tabidir.

Türkiye'nin **81 ilinin tamamı ve 600 ilçesi** (toplam **681 rehber · 172.000+ mekan**) için hazırlanmış, Google Haritalar verisine dayalı etkileşimli yeme-içme ve keşif rehberleri.

Bu depo, [Local Radar](https://github.com/cisey/local-radar) projesinin canlı çıktılarını, yapılandırılmış il veri katmanını (`data/iller/*.json`) ve Türkiye geneli keşif sayfalarını üreten betikleri barındırır; **GitHub Pages** üzerinden yayınlanır.

👉 **Canlı site:** [https://cisey.github.io/yemek/](https://cisey.github.io/yemek/)

## ✨ Özellikler ve Keşif Sayfaları

- 📱 **Telefon öncelikli tasarım & Koyu/Açık tema:** Hızlı açılan arayüz, katlanır filtre çekmecesi ve tarayıcıda hatırlanan `☀️ Açık` / `🌙 Koyu` tema geçişi
- 🔎 **Türkiye Geneli Arama (`ara.html`):** 81 ilde yemek veya mekan adına göre arama, kategori/il filtresi ve konuma göre sıralama. İl seçildiğinde yalnızca o ilin arama verisi yüklenir.
- 📍 **Yakınımdakiler (`yakinimda.html`) & Harita (`harita.html`, `bolge.html`):** Bulunduğun konuma en yakın iyi mekanlar veya Türkiye haritasından il/ilçe seçimi
- 🏛️ **İl & Mahalle Sayfaları (`il.html`, `mahalle.html`):** Her ilin öne çıkan kategorisi, ilçeleri, mahalle bazlı en iyi yerleri, TÜRKPATENT coğrafi işaretli tescilli lezzetleri ve gurman seçkileri
- 🏆 **Özel Seçkiler (`kesfet.html`):**
  - **En Popülerler (`ulusal.html`):** Türkiye Seçkisi (ilk 100) + 81 İlin Zirvesi
  - **Gizli Cevherler (`gizli.html`):** Az-orta yorumlu ama kendi ilindeki benzerlerinin belirgin üstünde puan alan yerler
  - **Tek İşin Ustaları (`ustalar.html`):** 20 yemek dalında yalnızca tek bir işe odaklanan ustalar
  - **İmza Lezzetler (`imza.html`):** Her ilde Türkiye ortalamasının katbekat üstünde yoğunlaşan yöresel yemekler
  - **Yürünebilir Lezzet Kümeleri (`kumeler.html`):** 250 m çevrede farklı türlerde en az 5 kaliteli mekan bulunan gastronomi durakları
  - **Yol Üstü Lezzet Molası (`yol.html`):** 21 ana şehirlerarası güzergâhta anayoldan en fazla 3 km sapmayla ulaşılan en iyi mola yerleri
  - **İllerin Lezzet DNA'sı (`dna.html`) & Türkiye'nin En'leri (`enler.html`) & İlçesinin Yıldızları (`ilce.html`)**
- 🍴 **Neler Yenir? (`populer/`):** 81 il ve büyük/turistik ilçeler için tek bakışlık misafir lezzet rehberleri (320+ sayfa)
- 🧭 **Doğru ilçe ataması:** Her mekan koordinatından gerçek il ve ilçesine (`geoBoundaries` sınır poligonlarıyla) yerleştirilir; komşu ilçenin mekanı yanlış rehberde görünmez

## ⭐ Sıralama Nasıl Yapılıyor?

Rehberler yalnızca puana ya da yalnızca yorum sayısına göre dizilmez. Az sayıda oyla alınmış 5,0 puanlar sıralamayı yanıltmasın diye her yerin puanı **yorum sayısıyla birlikte** Bayesçi ağırlıklı ortalamayla (**Güvenilir Skor**) değerlendirilir:

- Çok yorumu olan yerin puanına olduğu gibi güvenilir; az yorumlu yerin puanı ortalamaya doğru çekilir.
- Ölçek (`K`), rehberin ve kategorinin büyüklüğüne göre dinamik ayarlanır.
- İlçe rehberlerinin üstündeki **En iyi 10** kutusuna yalnızca puanı **4,3+** ve yeterli yorumu olan yerler girer; çeşitlilik için aynı türden en fazla 3 yer yer alır (il birleşik rehberlerinde bunun yerine o ilin **Neler Yenir?** misafir rehberi sunulur).
- Aynı mekan farklı taramalarda birden fazla kez bulunsa bile Google mekan kimliğine göre tek kayda indirilir.

Tüm formüller, özel seçki kuralları ve canlı hesap makinesi için: [Puanlama nasıl çalışıyor?](https://cisey.github.io/yemek/puanlama.html)

## 🛠️ Mimari ve Veri Akışı

Bu depo **tek doğruluk kaynağı (Single Source of Truth)** olarak yapılandırılmış JSON verilerini (`data/iller/*.json`) tutar; tüm HTML rehberler ve keşif sayfaları **GitHub Actions** tarafından otomatik derlenip yayınlanır:

1. **Tarama ve JSON Güncelleme ([cisey/local-radar](https://github.com/cisey/local-radar)):** Python tarama motoru ilçeleri tarar; `gece_tarama.py` yalnızca ilgili ilin `data/iller/<Il>.json` (Şema v2) ve `data/ilce_listesi.json` dosyalarını artımlı olarak güncelleyip tek commit'te bu depoya gönderir.
2. **Yapılandırılmış Veri Katmanı (`data/`):**
   - `data/iller/<Il>.json`: 81 ilin tekil mekan havuzu (Google Place ID ile benzersiz) + il ve 600 ilçe rehberinin tüm meta verileri ve mekan kimlik listeleri.
   - `data/ilce_listesi.json`: 681 rehberin özet, merkez ve sınır kutusu dizini.
   - `data/yol_cache/`: 20 şehirlerarası güzergâhın çevrimdışı OSRM rota geometrileri.
   - `ortak.py`: Tüm üretim betikleri için ortak JSON okuma, metin normalizasyonu, zincir/alkol/yemek-dışı filtreleme ve atomik dosya yazma katmanı.
3. **Otomatik Derleme ve Yayın (`.github/workflows/deploy-pages.yml`):**
   - `main` dalına her push'ta GitHub Actions `python3 site_derle.py --cikti _site` komutunu çalıştırır:
     - `rehber_uret.py` ile `templates/` şablonlarından **681 rehber HTML** ve **297+ "Neler yenir?" (`populer/`)** sayfasını derler,
     - 14 Türkiye geneli keşif betiğini (`ara`, `ulusal`, `gizli`, `ustalar`, `imza`, `ilce`, `dna`, `kumeler`, `yol`, `mahalle`, `kesfet`, `indeks`, `enler`, `il`) çalıştırır,
     - `seo_ekle.py` ile canonical, Open Graph, `schema.org/ItemList`, `sitemap.xml` ve `robots.txt` üretir,
     - `_site/` paketini bütünlük kontrolünden geçirip `actions/deploy-pages` ile doğrudan GitHub Pages'a yayınlar.
   - Türetilmiş HTML ve dizin dosyaları `.gitignore` ile repo geçmişinin dışında tutulur; böylece repo şişmez ve bot kaynaklı merge çakışması yaşanmaz.
   - Yerelde tam önizleme derlemek için `python site_derle.py --cikti _site` komutunu çalıştır (tek il için `python rehber_uret.py --il Gaziantep`). Eski derleyiciden kalma bir çıktı klasörü varsa ilk derlemede yeni bir klasör adı kullan. Derleyici, doğrulamadan sonra kendi işaretini taşıyan yayın paketini yeniler.

## 🗺️ Veri Kaynakları ve Lisanslar

- **Mekan verisi:** Herkese açık Google Haritalar verileri
- **Harita altlığı ve mahalle sınırları:** © [OpenStreetMap](https://www.openstreetmap.org/copyright) katkıcıları (ODbL) · güzergâh geometrileri: OSRM
- **İl ve ilçe sınırları:** [geoBoundaries](https://www.geoboundaries.org/) (William & Mary geoLab), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Coğrafi işaretler:** TÜRKPATENT Coğrafi İşaretler Veritabanı

## 🤝 İlgili Projeler

- [cisey/local-radar](https://github.com/cisey/local-radar): Modüler Python tarayıcı (`local_radar/`), masaüstü arayüzü, şablonlar ve gece tarama otomasyonu
- [Gizlilik ve Çerez Bilgilendirmesi](https://cisey.github.io/yemek/gizlilik.html)

## ⚠️ Uyarı

Bu rehberlerde gösterilen veriler, herkese açık Google Haritalar verilerinden kişisel ve eğitim amaçlı derlenmiştir. Puanlar, yorum sayıları ve çalışma durumları zamanla değişebilir; gitmeden önce güncel durumu kontrol edin. Google ile herhangi bir bağlantısı yoktur.

Gezginler ve yemek sevenler için ❤️ ile yapıldı.
