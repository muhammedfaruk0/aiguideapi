# SubTrack REST API

## 1. Proje Amacı ve Hedef Kullanıcı

**SubTrack REST API**, dijital abonelik servislerine ve bulut paketlerine ait yapılandırılmış bilgileri (`abonelik` kaynağı) HTTP üzerinden JSON formatında sunan ve SQLite veritabanında kalıcı olarak yöneten bir RESTful web servisidir.

> **Hedef Kullanıcı:** Bu API, öğrencilerin, yazılımcıların ve bireysel kullanıcıların dijital abonelik servislerini ve aylık bulut giderlerini kategorilerine göre sorgulayıp yönetebildiği web ve mobil bütçe uygulamalarına yapılandırılmış veri hizmeti sunar.

- **GitHub Repository:** https://github.com/muhammedfaruk0/subtrackapi

---

## 2. Teknik Mimari ve Seçim Gerekçeleri

- **Dil:** Python 3.11+
- **Framework:** **Flask** — Mikro-çatı yapısı sayesinde gereksiz soyutlama katmanı olmadan HTTP yöntemlerini (`GET`, `POST`, `PUT`, `DELETE`), durum kodlarını (`200`, `201`, `204`, `400`, `404`), JSON serileştirmesini ve uygulama fabrikası (`create_app`) desenini yalın ve okunabilir biçimde uygulamak için seçilmiştir.
- **Veritabanı:** **SQLite (`sqlite3`)** — Harici veritabanı sunucusu kurulumuna ihtiyaç duymadan tek dosyada (`data/abonelikler.db`) kalıcı depolama sağlaması, parametreli SQL sorgularını (`?`) desteklemesi ve `pytest` testlerinde geçici dosya (`tmp_path`) ile gerçek veriden tam yalıtım sunması nedeniyle tercih edilmiştir.
- **Otomatik Test:** **pytest** — `tests/test_api.py` içinde gerçek veriden tamamen ayrı bir geçici SQLite veritabanı kullanılarak T1–T10 ve ek doğrulama senaryolarını kapsayan 14 otomatik test yazılmıştır.

---

## 3. Dosya Yapısı

```text
subtrack-api/
├── app.py              # Flask uygulama fabrikası (create_app), doğrulama ve REST rotaları
├── db.py               # SQLite bağlantı yönetimi, şema yükleme ve CRUD sorgu işlevleri
├── schema.sql          # abonelik tablosu SQLite veritabanı şeması
├── seed.py             # Örnek dijital abonelik kayıtlarını yüklemek için yardımcı betik
├── requirements.txt    # Proje bağımlılıkları (Flask, pytest)
├── tests/
│   └── test_api.py     # T1–T14 pytest otomatik test senaryoları
├── screenshots/        # API yanıtları ve pytest çıktısı ekran görüntüleri
├── README.md           # Kurulum, çalıştırma, şema ve endpoint dokümantasyonu
├── AI_NOTLARI.md       # Yapay zekâ kullanım kaydı (5 tam prompt + 2 kod açıklaması)
└── TEST_NOTLARI.md     # T1–T10 test senaryoları tablosu ve pytest çıktısı
```

---

## 4. Veritabanı Şeması (`schema.sql`)

| Alan | Tür | Kural |
| :--- | :--- | :--- |
| `id` | `INTEGER` | Otomatik artan birincil anahtar (`PRIMARY KEY AUTOINCREMENT`) |
| `baslik` | `TEXT` | Zorunlu, boş bırakılamaz, en fazla 200 karakter |
| `aciklama` | `TEXT` | Zorunlu, boş bırakılamaz |
| `bilgi` | `TEXT` | Zorunlu, kategori ve abonelik planı bilgisi |
| `aylik_ucret` | `INTEGER` | İsteğe bağlı; verilirse `0` ile `50000` TL arasında tam sayı olmalı |
| `olusturma` | `TEXT` | Otomatik zaman damgası (`DEFAULT CURRENT_TIMESTAMP`) |

```sql
CREATE TABLE IF NOT EXISTS abonelik (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    baslik TEXT NOT NULL,
    aciklama TEXT NOT NULL,
    bilgi TEXT NOT NULL,
    aylik_ucret INTEGER,
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);
```

---

## 5. Kurulum, Çalıştırma ve Test Adımları

### 5.1. Bağımlılıkların Kurulumu

```bash
pip install -r requirements.txt
```

### 5.2. Örnek Verilerin Yüklenmesi (İsteğe Bağlı) ve Sunucuyu Çalıştırma

Uygulama başlatıldığında `schema.sql` otomatik olarak çalıştırılır. Örnek abonelik kayıtlarını yüklemek ve API'yi başlatmak için:

```bash
python seed.py
python app.py
```

Sunucu varsayılan olarak `http://127.0.0.1:5001` adresinde çalışır (`PORT` ortam değişkeni ile değiştirilebilir).

### 5.3. Otomatik Testlerin Çalıştırılması (`pytest`)

Testler `tmp_path` üzerinde gerçek veritabanından (`data/abonelikler.db`) tamamen ayrı geçici bir SQLite veritabanı ile çalışır:

```bash
pytest -v
```

---

## 6. Endpoint Tablosu

| Yöntem | Yol | Açıklama | Başarı Kodu | Hata Kodları |
| :--- | :--- | :--- | :---: | :---: |
| `GET` | `/` | API tanıtımı ve tüm endpoint listesi (ana ekran) | `200` | — |
| `GET` | `/api/abonelikler` | Tüm kayıtları dizi olarak döndürür; `?q=` ile başlıkta arama yapar | `200` | — |
| `GET` | `/api/abonelikler/<id>` | Belirtilen `id` değerine sahip tek abonelik kaydını döndürür | `200` | `404` |
| `POST` | `/api/abonelikler` | Yeni bir dijital abonelik kaydı oluşturur | `201` | `400` |
| `PUT` | `/api/abonelikler/<id>` | Mevcut bir kaydı günceller (kayıt tutarlılığını korur) | `200` | `400`, `404` |
| `DELETE` | `/api/abonelikler/<id>` | Belirtilen `id` değerine sahip abonelik kaydını siler | `204` | `404` |

### Örnek İstekler

**Yeni Kayıt Oluşturma (`POST /api/abonelikler`):**

```bash
curl -X POST http://127.0.0.1:5001/api/abonelikler \
  -H "Content-Type: application/json" \
  -d '{"baslik": "Spotify Premium Öğrenci", "aciklama": "Reklamsız müzik ve çevrimdışı dinleme planı.", "bilgi": "Müzik & Medya · Öğrenci Planı", "aylik_ucret": 55}'
```

**Başlıkta Büyük/Küçük Harf Duyarsız Arama (`GET /api/abonelikler?q=spotify`):**

```bash
curl "http://127.0.0.1:5001/api/abonelikler?q=spotify"
```
