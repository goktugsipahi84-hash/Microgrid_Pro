# ⚡ Microgrid Pro

**Mikroşebeke Tasarım ve Fizibilite Platformu**

Microgrid Pro; fotovoltaik enerji sistemi, batarya depolama, şebeke etkileşimi ve ekonomik fizibilite analizlerini tek bir web uygulamasında birleştiren Python ve Streamlit tabanlı bir mühendislik karar destek platformudur.

Uygulama, kullanıcıdan alınan proje ve tüketim bilgilerini kullanarak teknik sistem önerileri oluşturur, enerji akışını simüle eder, farklı tasarım senaryolarını karşılaştırır ve profesyonel PDF ön fizibilite raporu üretir.

> Bu proje, elektrik-elektronik mühendisliği bitirme projesi ve portföy çalışması kapsamında geliştirilmektedir.

---

## 🎯 Projenin Amacı

Microgrid Pro’nun temel amacı, mikroşebeke projelerinde ihtiyaç duyulan farklı analizleri tek bir platform altında toplamaktır.

Platform aşağıdaki sorulara ön fizibilite seviyesinde cevap vermeyi hedefler:

- Tesise ne kadar PV gücü kurulabilir?
- PV sistemi yılda yaklaşık ne kadar enerji üretir?
- Uygun batarya kapasitesi ne olmalıdır?
- Sistem şebeke bağımlılığını ne kadar azaltabilir?
- Batarya gün içerisinde nasıl şarj ve deşarj olur?
- Projenin tahmini yatırım maliyeti ve geri ödeme süresi nedir?
- Farklı PV ve batarya senaryolarından hangisi daha avantajlıdır?
- Proje verilerinde eksiklik veya teknik tutarsızlık bulunuyor mu?

---

## ✨ Temel Özellikler

### 📋 Proje ve Tüketim Bilgileri

- Proje adı, müşteri ve tesis bilgileri
- Konut, ticari, sanayi, tarımsal ve kritik tesis profilleri
- Günlük ve yıllık tüketim girişleri
- Pik güç, kritik yük ve güç faktörü bilgileri
- Profil tabanlı otomatik başlangıç değerleri

### 🗺️ Harita ve Konum Seçimi

- OpenStreetMap tabanlı interaktif harita
- Adres arama
- Haritadan koordinat seçimi
- İki aşamalı konum doğrulama
- Enlem ve boylam bilgilerinin projeye kaydedilmesi

### ☀️ PVGIS Güneş Enerjisi Analizi

- Konuma bağlı PV üretim tahmini
- PVGIS API entegrasyonu
- Panel eğimi ve azimut seçimi
- Sistem kayıplarının hesaba katılması
- Aylık ve yıllık enerji üretimi
- Özgül üretim hesabı
- Profesyonel ve indirilebilir grafikler

### 🧠 Akıllı Sistem Önerisi

- PV kurulu gücü önerisi
- Panel modeli ve panel adedi seçimi
- İnverter modeli ve inverter adedi önerisi
- Batarya modeli ve modül adedi önerisi
- Gerçek kurulu güç hesabı
- JSON tabanlı ekipman veri tabanı

### 🔋 Batarya Boyutlandırma

- Kritik yük analizi
- Hedef yedekleme süresi
- Minimum enerji rezervi
- Kullanılabilir batarya kapasitesi
- Batarya güç ve enerji kontrolü
- Tahmini yedekleme süresi
- Batarya modeli karşılaştırması

### ⚡ Şebeke ve Tarife Analizi

- Elektrik tüketim ve üretim dengesi
- Şebekeden alınan enerji
- Şebekeye verilen fazla enerji
- PV öz tüketim oranı
- Şebeke bağımlılığı
- PV öncesi ve sonrası enerji maliyeti
- Yıllık tahmini tasarruf
- Tek ve çok zamanlı tarife desteği

### 🔄 24 Saatlik Enerji Akış Simülasyonu

- Temsilî günlük yük profili
- Saatlik PV üretim profili
- Batarya şarj ve deşarj modeli
- Batarya SOC takibi
- Şebekeden enerji alımı
- Şebekeye enerji aktarımı
- Karşılanamayan yük analizi
- PV üretim kısıntısı
- Öz yeterlilik ve PV öz tüketim oranı
- Profesyonel saatlik enerji grafikleri

### 📊 Senaryo Karşılaştırma

Üç farklı sistem yaklaşımı karşılaştırılabilir:

1. **Ekonomik Senaryo**
   - Daha düşük yatırım
   - Daha kısa geri ödeme hedefi

2. **Dengeli Senaryo**
   - Enerji performansı ve yatırım dengesi

3. **Yüksek Bağımsızlık Senaryosu**
   - Daha yüksek öz yeterlilik
   - Daha düşük şebeke bağımlılığı

Her senaryo için aşağıdaki değerler hesaplanır:

- PV kurulu gücü
- Batarya kapasitesi
- Yıllık PV üretimi
- Öz yeterlilik
- Şebeke bağımlılığı
- Toplam yatırım
- Yıllık tasarruf
- Basit geri ödeme süresi
- Net bugünkü değer
- İç verim oranı
- ROI

### 💰 Ekonomik Fizibilite

- PV yatırım maliyeti
- Batarya yatırım maliyeti
- EMS ve projelendirme giderleri
- İşletme ve bakım maliyeti
- Enflasyon varsayımı
- İskonto oranı
- Elektrik fiyat artışı
- PV üretim kaybı
- Batarya yenileme maliyeti
- Basit geri ödeme süresi
- İskontolu geri ödeme süresi
- Net bugünkü değer
- İç verim oranı
- ROI
- Ömür boyu net kazanç
- Yıllık ve kümülatif nakit akışı

### 🛡️ Akıllı Proje Kontrolü

- Eksik temel bilgiler
- Konum onayı
- Günlük ve yıllık tüketim tutarlılığı
- Yük faktörü
- Güç faktörü
- PV özgül üretim kontrolü
- PV alan yeterliliği
- PV/inverter güç oranı
- Batarya güç-kapasite oranı
- Batarya SOC sınırları
- Kritik yük yedekleme kontrolü
- Tarife ve tasarruf tutarlılığı
- Simülasyonda karşılanamayan yük
- Ekonomik fizibilite riskleri
- Genel proje hazırlık puanı

### 🧪 Uçtan Uca Sistem Testi

- Tüm modüllerin çalışma durumu
- Modüller arası veri uyumluluğu
- Ortak değerlerin karşılaştırılması
- Veri çelişkilerinin tespit edilmesi
- Ana proje verisinin senkronize edilmesi
- PDF motoru kontrolü
- JSON proje kayıt testi
- Genel sistem hazırlık puanı

### 📄 Profesyonel PDF Raporu

PDF raporu aşağıdaki bölümleri içerir:

- Proje özeti
- Konum bilgileri
- Elektrik tüketim bilgileri
- PV sistemi sonuçları
- Batarya sistemi sonuçları
- Şebeke ve tarife analizi
- 24 saatlik simülasyon
- Ekonomik fizibilite
- Otomatik genel değerlendirme
- Aylık PV üretim grafiği
- Saatlik enerji akışı grafiği
- Batarya SOC grafiği
- Nakit akışı grafiği
- Senaryo karşılaştırma grafikleri

### 💾 Proje Kaydetme ve Açma

- Proje bilgilerinin JSON dosyasına kaydedilmesi
- PV, batarya, şebeke ve ekonomi sonuçlarının saklanması
- Simülasyon sonuçlarının saklanması
- Kayıtlı projenin yeniden açılması
- Eski proje dosyalarıyla geriye dönük uyumluluk
- Yeni proje başlatma

---

## 🖥️ Kullanılan Teknolojiler

- **Python**
- **Streamlit**
- **Plotly**
- **Pandas**
- **NumPy**
- **Matplotlib**
- **PVGIS API**
- **OpenStreetMap**
- **Folium**
- **Geopy**
- **ReportLab**
- **pypdf**
- **JSON**
- **Git ve GitHub**

---

## 📁 Proje Yapısı

```text
Microgrid_Pro/
│
├── app.py
├── config.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── assets/
│   └── css/
│       └── style.css
│
├── core/
│   ├── calculations.py
│   ├── constants.py
│   ├── helpers.py
│   ├── project_state.py
│   └── validators.py
│
├── database/
│   ├── batteries.json
│   ├── cables.json
│   ├── inverters.json
│   ├── panels.json
│   └── tariffs.json
│
├── modules/
│   ├── battery.py
│   ├── dashboard.py
│   ├── design.py
│   ├── economics.py
│   ├── general.py
│   ├── grid.py
│   ├── maps.py
│   ├── project_files.py
│   ├── report.py
│   ├── scenarios.py
│   ├── sidebar.py
│   ├── simulation.py
│   ├── solar.py
│   ├── system_test.py
│   ├── theme.py
│   └── validation.py
│
├── services/
│   ├── battery_sizing.py
│   ├── data_audit.py
│   ├── economics_analysis.py
│   ├── grid_analysis.py
│   ├── location_search.py
│   ├── profile_assistant.py
│   ├── project_validator.py
│   ├── pvgis.py
│   ├── recommender.py
│   ├── scenario_analysis.py
│   └── simulation_engine.py
│
└── utils/
    ├── chart_tools.py
    ├── file_manager.py
    ├── pdf_generator.py
    └── pdf_visual_appendix.py
```

---

## 🚀 Kurulum

### Gereksinimler

- Python **3.12 veya daha yeni**
- `pip`
- İnternet bağlantısı: PVGIS üretim analizi ve adres arama için

> Son birleşik sürüm Python 3.13 ortamında test edilmiştir.

### 1. Projeyi bilgisayarına indir

GitHub repository sayfasındaki **Code** menüsünden HTTPS adresini kullanarak projeyi klonlayabilir veya **Download ZIP** seçeneğiyle indirebilirsin. Klonlama sonrasında proje klasörüne gir:

```bash
cd Microgrid_Pro
```

### 2. Sanal ortam oluştur

Windows:

```bash
python -m venv .venv
```

Sanal ortamı etkinleştir:

```bash
.venv\Scripts\activate
```

macOS veya Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Gerekli paketleri yükle

```bash
pip install -r requirements.txt
```

### 4. Uygulamayı çalıştır

```bash
streamlit run app.py
```

Tarayıcı otomatik olarak açılmazsa terminalde gösterilen yerel adresi kullan:

```text
http://localhost:8501
```

---

## 🧭 Önerilen Kullanım Sırası

```text
Genel Bilgiler
      ↓
Harita ve Konum
      ↓
Sistem Önerisi
      ↓
PV Sistemi
      ↓
Batarya
      ↓
Şebeke Analizi
      ↓
24 Saatlik Simülasyon
      ↓
Senaryo Karşılaştırma
      ↓
Ekonomik Analiz
      ↓
Proje Kontrolü
      ↓
Sistem Testi
      ↓
Dashboard
      ↓
PDF Raporu
      ↓
Proje Dosyasını Kaydet
```

---

## 🗃️ Ekipman Veri Tabanı

Uygulamada JSON tabanlı örnek ekipman veri tabanları kullanılmaktadır:

- PV panel modelleri
- İnverter modelleri
- Batarya modelleri
- Kablo bilgileri
- Tarife örnekleri

Veri tabanındaki fiyat ve teknik bilgiler örnek veya ön tasarım amaçlı olabilir. Gerçek projelerde güncel üretici veri sayfaları ve tedarikçi teklifleri kullanılmalıdır.

---

## ⚠️ Mühendislik Uyarısı

Microgrid Pro bir **ön fizibilite ve karar destek aracıdır**.

Uygulama sonuçları aşağıdakilerin yerine geçmez:

- Onaylı elektrik projesi
- Saha keşfi
- Ölçülmüş saatlik yük profili
- Statik ve mekanik hesaplar
- Kısa devre ve koruma koordinasyonu
- Dağıtım şirketi bağlantı görüşü
- Güncel elektrik tarifesi
- Güncel mevzuat kontrolü
- Üretici garantisi ve teknik sınırları
- Yetkili mühendis onayı

Gerçek yatırım ve uygulama kararından önce bütün sonuçlar uzman mühendisler tarafından doğrulanmalıdır.

---

## 🔒 Veri Gizliliği

Proje verileri varsayılan olarak kullanıcının aktif Streamlit oturumunda tutulur.

Kullanıcı proje dosyasını indirmediği sürece uygulama otomatik olarak kalıcı bir proje veri tabanı oluşturmaz. JSON proje dosyalarının güvenli şekilde saklanması kullanıcının sorumluluğundadır.

PV üretim analizi sırasında konum ve sistem bilgileri PVGIS servisine; adres araması sırasında adres/konum bilgileri Nominatim servisine gönderilebilir.

Gerçek müşteri, tesis, tüketim veya finansal verileriyle internete açık kullanımda erişim kontrolü ve HTTPS kullanılmalıdır. Gizli anahtarlar `.env` veya `.streamlit/secrets.toml` içerisinde tutulmalı ve GitHub'a gönderilmemelidir. Ayrıntılar için [`SECURITY.md`](SECURITY.md) dosyasına bakılabilir.

---

## 🧪 Test ve Kalite Kontrolü

Geliştirme sürecinde ana kullanıcı akışı, harita seçimi, analiz modülleri, proje kaydetme/açma ve PDF üretimi test edilmiştir. Repository içindeki GitHub Actions iş akışı her gönderimde aşağıdaki kontrolleri çalıştıracak şekilde yapılandırılmıştır:

- Python sözdizimi derleme kontrolü
- Bağımlılık tutarlılığı kontrolü
- Ruff kod kalite taraması
- Bandit statik güvenlik taraması
- `pip-audit` bağımlılık zafiyeti kontrolü

Yayın paketi için yapılan açık kaynak ve kişisel veri kontrolünün özeti [`FINAL_AUDIT_REPORT.md`](FINAL_AUDIT_REPORT.md) dosyasındadır.

---

## 📌 Proje Kapsamı

Bu sürüm aşağıdaki analiz seviyesine odaklanmaktadır:

- Ön boyutlandırma
- Teknik ön fizibilite
- Temsilî günlük enerji analizi
- Ekonomik fizibilite
- Sistem senaryosu karşılaştırması
- Otomatik raporlama

Bu sürümde 8760 saatlik yıllık optimizasyon, ayrıntılı kablo-koruma tasarımı ve matematiksel PV-batarya optimizasyonu hedeflenmemiştir.

---

## 🤝 Katkı Sağlama

Hata bildirimleri, geliştirme önerileri ve kod katkıları GitHub Issues ve Pull Requests üzerinden iletilebilir. Katkı yapmadan önce mevcut kapsamı, mühendislik uyarılarını ve [`SECURITY.md`](SECURITY.md) dosyasındaki güvenlik kurallarını inceleyin.

---

## ™️ Ticari Marka ve Veri Notu

Uygulamada örnek olarak yer alan üretici, marka ve model adları ilgili hak sahiplerine aittir. Bu proje söz konusu üreticiler tarafından desteklenmemekte veya onaylanmamaktadır. Ekipman, fiyat ve tarife verileri eğitim ve ön fizibilite amacıyla örneklendirilmiştir; gerçek projelerde güncel ve resmî kaynaklarla doğrulanmalıdır.

---

## 📜 Lisans

Bu proje **MIT Lisansı** altında yayımlanmıştır. Ayrıntılar için [`LICENSE`](LICENSE) dosyasına bakın.
