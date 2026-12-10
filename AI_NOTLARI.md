# Yapay Zekâ Kullanım Kaydı (SubTrack REST API)

Bu belgede projenin geliştirme aşamalarında kullanılan yapay zekâ istemleri (tam metin olarak), alınan yanıtların özeti, kabul/değiştirme kararları ve kendi sözlerimle yazılmış iki kod açıklaması yer almaktadır.

---

## 1. Yapay Zekâ Prompt Kayıtları

### Prompt 1 – Planlama ve REST Endpoint Tasarımı
- **Tarih:** 06.12.2026
- **Kullanılan Araç:** Gemini / GitHub Copilot Sohbet Asistanı
- **Amaç:** Dijital abonelik ve bulut servisleri kaynağı için REST kurallarına uygun tablo alanlarını, HTTP durum kodlarını ve modüler dosya yapısını planlamak.
- **Promptun Tam Metni:**
  > Python 3.11+ ve Flask kullanarak dijital abonelikleri ve bulut servis paketlerini yöneten "SubTrack REST API" adında bir REST API projesi geliştireceğim. Veritabanı olarak SQLite (sqlite3 modülü) ve test aracı olarak pytest kullanılacak. Kaynak adı "abonelik", uç nokta yolu "/api/abonelikler" olacak. Bana app.py, db.py, schema.sql, requirements.txt ve tests/ klasöründen oluşan temiz bir proje planı, tablo alan kuralları (zorunlu metin alanları ve isteğe bağlı aylık ücret sayısal alanı dahil) ve her endpoint için dönmesi gereken HTTP başarı/hata durum kodlarını çıkarır mısın?
- **Alınan Yanıtın Özeti:**
  Asistan; `id`, `baslik`, `aciklama`, `kategori` ve `aylik_ucret` alanlarından oluşan bir tablo önerdi. `GET /`, `GET /api/abonelikler` (`?q=` arama parametreli), `GET /api/abonelikler/<id>`, `POST /api/abonelikler` (`201`/`400`), `PUT /api/abonelikler/<id>` (`200`/`400`/`404`) ve `DELETE /api/abonelikler/<id>` (`204`/`404`) uç noktalarını tanımladı ve test yalıtımı için Flask `create_app(test_config)` uygulama fabrikası desenini tavsiye etti.
- **Karar ve Gerekçesi:** **Değiştirerek Kabul Edildi.**
  Önerilen endpoint tablosu ve `create_app` fabrikası REST standartlarına tam uyduğu için kabul edildi. Hem kategori hem de paket türünü (örn. *"Bulut Depolama · Aile Paylaşımlı"*) tek alanda esnek ifade edebilmek için `kategori` alan adı `bilgi` olarak düzenlendi ve çalışma portu `PORT` ortam değişkeniyle yapılandırılabilir hale getirildi.

---

### Prompt 2 – SQLite Şeması ve Bağlantı Yönetimi (`db.py`)
- **Tarih:** 06.12.2026
- **Kullanılan Araç:** Gemini / GitHub Copilot Sohbet Asistanı
- **Amaç:** SQLite bağlantılarının her istek sonunda güvenli kapatılmasını ve parametreli SQL sorgularıyla CRUD işlemlerinin ayrı bir modülde toplanmasını sağlamak.
- **Promptun Tam Metni:**
  > Flask uygulamam için sqlite3 standart kütüphanesini kullanan bir db.py modülü yazar mısın? Bağlantılar Flask'in g nesnesinde tutulsun ve istek bittiğinde teardown_appcontext ile kesin olarak kapatılsın. schema.sql dosyasını okuyup tabloyu oluşturan init_db fonksiyonu ile tum_abonelikleri_getir(arama_sorgusu), abonelik_getir(abonelik_id), abonelik_ekle, abonelik_guncelle ve abonelik_sil fonksiyonlarını SQL enjeksiyonuna karşı parametreli (?) sorgularla ve sqlite3.Row sözlük dönüşümüyle hazırla.
- **Alınan Yanıtın Özeti:**
  `get_db()` ve `close_db()` fonksiyonlarıyla istek bazlı bağlantı yaşam döngüsünü yöneten, `sqlite3.Row` sonuçlarını Python `dict` yapısına dönüştüren ve tüm `SELECT`, `INSERT`, `UPDATE`, `DELETE` sorgularında `?` yer tutucusu kullanan bir `db.py` modülü üretildi.
- **Karar ve Gerekçesi:** **Değiştirerek Kabul Edildi.**
  `g` ve `teardown_appcontext` yapısı sızıntısız bağlantı yönetimi sağladığı için kabul edildi. Ek olarak `init_db()` fonksiyonunda uygulama bağlamı dışında açık bağlantı kalmaması için `contextlib.closing` sarmalayıcısı eklendi ve `data/` klasörü yoksa otomatik oluşturan `Path.mkdir(parents=True, exist_ok=True)` satırı dahil edildi.

---

### Prompt 3 – Veri Doğrulama ve JSON Hata Yönetimi (`app.py`)
- **Tarih:** 07.12.2026
- **Kullanılan Araç:** Gemini / GitHub Copilot Sohbet Asistanı
- **Amaç:** Geçersiz JSON gövdelerini, eksik/hatalı alanları ve beklenmeyen HTTP hatalarını HTML yerine tutarlı JSON formatında (`{"hata": "..."}`) döndürmek.
- **Promptun Tam Metni:**
  > Flask REST API'mde POST ve PUT uç noktaları için sıkı bir veri doğrulama katmanı kurmak istiyorum. İstek gövdesi bozuk JSON ise, boşsa veya JSON nesnesi (dict) değilse 400 dönsün. baslik, aciklama ve bilgi alanları zorunlu metin olsun; baslik boşluklardan arındırıldığında boş olamasın ve en fazla 200 karakter olabilsin. aylik_ucret alanı isteğe bağlı olsun ama gönderildiyse 0 ile 50000 TL arasında tam sayı olması zorunlu olsun (negatif sayılar reddedilsin). Ayrıca 400, 404, 405 ve 500 hatalarının tamamı HTML yerine {"hata": "açıklama"} şeklinde application/json döndürsün.
- **Alınan Yanıtın Özeti:**
  `request.get_json(silent=True)` kullanan bir doğrulama fonksiyonu, alan kontrolleri ve `@app.errorhandler` dekoratörleri önerildi. Ayrıca `PUT` işleminde gönderilmeyen alanların mevcut kayıttan korunarak doğrulanması yaklaşımı paylaşıldı.
- **Karar ve Gerekçesi:** **Değiştirerek Kabul Edildi.**
  Yanıttaki iki kritik kenar durum iyileştirildi: (1) Python'da `isinstance(True, int)` ifadesi `True` döndürdüğü için `aylik_ucret` doğrulamasına özellikle `isinstance(deger, bool)` kontrolü eklendi; (2) İstemci `Content-Type` başlığını eksik gönderse bile bozuk JSON gövdesini yakalayabilmek için `request.get_data(as_text=True)` üzerinde doğrudan `json.loads()` denetimi uygulandı ve Türkçe karakterlerin kaçış dizisi (`\u...`) olmadan okunması için `app.json.ensure_ascii = False` ayarı eklendi.

---

### Prompt 4 – Yalıtılmış Veritabanı ile Pytest Otomatik Testleri (`tests/test_api.py`)
- **Tarih:** 08.12.2026
- **Kullanılan Araç:** Gemini / GitHub Copilot Sohbet Asistanı
- **Amaç:** Gerçek veritabanına dokunmadan tüm CRUD, arama, kalıcılık ve hata senaryolarını doğrulayan en az 10 adet `pytest` testi oluşturmak.
- **Promptun Tam Metni:**
  > SubTrack Flask REST API'm için tests/test_api.py dosyasını pytest kullanarak yazmak istiyorum. Testler gerçek data/abonelikler.db veritabanını kesinlikle kullanmamalı; pytest'in tmp_path fixture'ı ile her testte ayrı bir geçici SQLite dosyası kullanmalı. Şu senaryoların hepsini kapsasın: (T1) veri yokken GET boş dizi, (T2) geçerli abonelik ile POST 201, (T3) baslik eksik POST 400, (T4) olmayan id GET 404, (T5) PUT ile güncelleme ve GET ile doğrulama, (T6) DELETE 204 ve ardından GET 404, (T7) ?q= ile büyük/küçük harf karışık arama, (T8) uygulamayı aynı veritabanı dosyasıyla yeniden oluşturup kalıcılık testi, (T9) bozuk JSON ile POST 400, (T10) GET / ana ekran tanıtımı.
- **Alınan Yanıtın Özeti:**
  `tmp_path` ve `app.test_client()` fixture'larını kullanan T1–T10 test fonksiyonları üretildi. T8 senaryosu için aynı geçici SQLite dosya yoluna bağlanan iki ayrı `create_app()` örneği üzerinden veri kalıcılığı doğrulandı.
- **Karar ve Gerekçesi:** **Değiştirerek Kabul Edildi.**
  T1–T10 testlerinin tamamı kabul edildi. Test kapsamını güçlendirmek adına 200 karakter sınırını aşan başlık testi (T11), negatif aylık ücret ve boolean tip testi (T12), olmayan kayda `PUT`/`DELETE` 404 testi (T13) ve yalnızca boşluk içeren `?q=   ` sorgu testi (T14) eklenerek toplam test sayısı 14'e çıkarıldı.

---

### Prompt 5 – Hata Ayıklama: Türkçe ve İngilizce `I / ı / İ / i` Arama Sorunu
- **Tarih:** 09.12.2026
- **Kullanılan Araç:** Gemini / GitHub Copilot Sohbet Asistanı
- **Amaç:** `pytest` çalıştırıldığında T7 arama testinde ortaya çıkan büyük/küçük harf dönüşüm hatasını gidermek.
- **Promptun Tam Metni:**
  > SQLite üzerinde Türkçe büyük/küçük harf duyarsız arama yapmak için Python'da `str(metin).replace("İ", "i").replace("I", "ı").casefold()` şeklinde bir SQLite özel fonksiyonu (TR_LOWER) tanımladım. Türkçe "ÖĞRENCİ" araması "Spotify Öğrenci Paketi" kaydını buluyor fakat `?q=cOpIlOt` araması "GitHub Copilot Pro" kaydını bulamıyor ve pytest T7 testi başarısız oluyor. Hem Türkçe karakterli kelimelerde (Öğrenci, İçerik, Üretkenlik) hem de İngilizce servis isimlerinde (GitHub Copilot, Spotify, iCloud) büyük/küçük harf duyarsız aramanın doğru çalışması için bu normalizasyon fonksiyonunu nasıl düzeltmeliyim?
- **Alınan Yanıtın Özeti:**
  Sorunun `"cOpIlOt"` ifadesindeki büyük `"I"` harfinin `"ı"` harfine çevrilmesinden (`"copılot"`), veritabanındaki `"GitHub Copilot Pro"` kaydında ise noktalı `"i"` bulunmasından kaynaklandığı açıklandı. Arama karşılaştırmasına özel olarak `İ`, `I` ve `ı` karakterlerinin tamamının ortak `"i"` harfine normalize edilip ardından `.casefold()` uygulanması önerildi.
- **Karar ve Gerekçesi:** **Kabul Edildi.**
  `db.py` içindeki `tr_kucuk_harf` fonksiyonu `.replace("İ", "i").replace("I", "i").replace("ı", "i").casefold()` olarak güncellendi. Değişiklik sonrasında `pytest -v` yeniden çalıştırıldı ve hem `?q=cOpIlOt` hem de `?q=ÖĞRENCİ` sorgularını içeren 14 testin tamamı hatasız geçti.

---

## 2. Kod Açıklamaları (Kendi Sözlerimle)

### Açıklama 1: Bir Route Fonksiyonunun İsteği İşleyişi (`app.py` – `abonelik_olustur`)

**Dosya Adı:** `app.py`

```python
@app.post("/api/abonelikler")
def abonelik_olustur():
    """JSON govdesini dogrulayarak yeni bir abonelik kaydi olusturur (201)."""
    veri, json_hatasi = istek_json_oku()
    if json_hatasi is not None or veri is None:
        return jsonify({"hata": json_hatasi}), 400

    temiz_veri, dogrulama_hatasi = abonelik_verisi_dogrula(veri)
    if dogrulama_hatasi is not None or temiz_veri is None:
        return jsonify({"hata": dogrulama_hatasi}), 400

    yeni_kayit = db.abonelik_ekle(
        baslik=temiz_veri["baslik"],
        aciklama=temiz_veri["aciklama"],
        bilgi=temiz_veri["bilgi"],
        aylik_ucret=temiz_veri["aylik_ucret"],
    )
    return jsonify(yeni_kayit), 201
```

**Kendi Sözlerimle Açıklaması:**
Bu fonksiyon istemciden `/api/abonelikler` adresine gelen HTTP `POST` isteklerini üç aşamada karşılar. İlk aşamada `istek_json_oku()` yardımcı fonksiyonunu çağırarak gelen ham gövdenin boş olup olmadığını, geçerli bir JSON sözdizimine sahip olup olmadığını ve bir JSON nesnesi (`dict`) olup olmadığını kontrol eder; eğer bozuk bir JSON gönderilmişse veritabanına hiç gitmeden `400 Bad Request` durum koduyla JSON formatında hata mesajı döndürür. İkinci aşamada `abonelik_verisi_dogrula(veri)` fonksiyonu ile `baslik`, `aciklama` ve `bilgi` alanlarının dolu metin olduğu, başlığın 200 karakteri aşmadığı ve isteğe bağlı `aylik_ucret` alanının `0–50000` TL aralığında tam sayı olduğu denetlenir; kural ihlali varsa yine `400` döner. Tüm kontroller başarılıysa üçüncü aşamada temizlenmiş veriler `db.abonelik_ekle()` fonksiyonuna aktarılır, kayıt SQLite veritabanına kalıcı olarak yazılır ve oluşan kaydın `id` ile `olusturma` zaman damgasını içeren JSON temsili REST standardına uygun olarak `201 Created` koduyla istemciye gönderilir.

---

### Açıklama 2: Parametreli Arama SQL Sorgusu ve Doğrulama Koşulu (`db.py` – `tum_abonelikleri_getir`)

**Dosya Adı:** `db.py`

```python
def tum_abonelikleri_getir(arama_sorgusu: str | None = None) -> list[dict[str, Any]]:
    veritabani = get_db()
    temiz_sorgu = (arama_sorgusu or "").strip()

    if temiz_sorgu:
        desen = f"%{tr_kucuk_harf(temiz_sorgu)}%"
        satirlar = veritabani.execute(
            """
            SELECT id, baslik, aciklama, bilgi, aylik_ucret, olusturma
            FROM abonelik
            WHERE TR_LOWER(baslik) LIKE ?
            ORDER BY id ASC
            """,
            (desen,),
        ).fetchall()
    else:
        satirlar = veritabani.execute(
            "SELECT id, baslik, aciklama, bilgi, aylik_ucret, olusturma FROM abonelik ORDER BY id ASC"
        ).fetchall()

    return [satir_sozluge_cevir(satir) for satir in satirlar if satir is not None]
```

**Kendi Sözlerimle Açıklaması:**
Bu fonksiyon `/api/abonelikler` uç noktasına gelen listeleme ve `?q=` arama isteklerinin SQLite sorgusunu yürütür. Önce `arama_sorgusu` parametresinin `None` olma ihtimaline karşı güvenli biçimde boş metne çevirip `.strip()` ile başındaki ve sonundaki boşlukları temizler; böylece `?q=` boş gönderildiğinde veya yalnızca boşluk karakterlerinden oluştuğunda `else` bloğuna geçerek tablodaki tüm kayıtları `id` sırasına göre döndürür. Eğer geçerli bir arama metni varsa, SQLite'ın yerleşik `LOWER()` fonksiyonu Türkçe karakterleri (`İ, I, Ş, Ğ, Ü, Ö, Ç`) doğru küçültemediği için bağlantı açılırken kaydettiğimiz `TR_LOWER` özel fonksiyonunu hem aranan ifadeye hem de `baslik` sütununa uygular. Arama kelimesinin iki yanına `%` jokeri eklenerek başlığın herhangi bir yerinde geçen ifadeler yakalanır ve değer SQL metnine doğrudan birleştirilmek yerine `?` parametresiyle (`(desen,)`) gönderildiği için SQL enjeksiyonu riski tamamen engellenir.
