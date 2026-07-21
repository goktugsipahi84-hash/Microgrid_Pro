# Microgrid Pro — Açık Kaynak Yayın Kontrolü

## Yayın durumu

Bu kaynak paketi; eğitim, portföy ve mikroşebeke ön fizibilite çalışmaları için GitHub üzerinde herkese açık yayımlanmaya hazırlanmıştır. Uygulama bir karar destek aracıdır ve onaylı elektrik projesi, saha keşfi, mevzuat uygunluğu veya yatırım garantisi yerine geçmez.

## Pakette uygulanan kontroller

- Sanal ortam, Git geçmişi, önbellek ve gizli ortam dosyaları dağıtım paketinden çıkarıldı.
- Kişisel isim, e-posta, sosyal medya bağlantısı, yerel bilgisayar yolu ve gerçek adres örneği kaldırıldı.
- Python kaynaklarında sözdizimi derleme kontrolü yapıldı.
- Ruff kod kalitesi ve Bandit statik güvenlik taramaları bulgusuz tamamlandı.
- JSON yapılandırma ve veri tabanı dosyalarının geçerliliği kontrol edildi.
- Sistem önerisi, batarya, tarife/şebeke, 24 saatlik simülasyon, ekonomi ve senaryo servisleri örnek verilerle çalıştırıldı.
- Geçerli proje JSON paketinin kaydedilip yeniden açılması ve bozuk JSON dosyalarının reddedilmesi kontrol edildi.
- Standart ve görselli PDF rapor üretimi duman testinden geçirildi.
- API anahtarı, erişim belirteci, parola ve özel anahtar kalıpları için metin taraması yapıldı.
- `.gitignore`, Streamlit güvenlik ayarları, Dependabot ve GitHub Actions yapılandırmaları korundu.
- Açık kaynak kullanım için MIT Lisansı eklendi.

## Güvenlik ve gizlilik sınırları

- Gerçek müşteri, tesis, tüketim veya finansal verileri herkese açık örnek dosyalara eklenmemelidir.
- PVGIS ve Nominatim istekleri konum ve sistem parametrelerini harici servislere iletebilir.
- Herkese açık üretim ortamında kimlik doğrulama, HTTPS, erişim kontrolü, rate limiting ve kayıt politikaları ayrıca uygulanmalıdır.
- Hiçbir statik tarama sıfır hata veya mutlak güvenlik garantisi vermez; bağımlılık uyarıları düzenli olarak izlenmelidir.

## Sonuç

**Kaynak paket, kişisel veri içermeyen ve lisanslanmış bir GitHub yayını için hazırdır.**
