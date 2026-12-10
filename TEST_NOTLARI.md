# Test Sonuçları ve Pytest Raporu (SubTrack REST API)

Tüm test senaryoları gerçek veritabanından (`data/abonelikler.db`) tamamen ayrı geçici bir SQLite test veritabanı (`tmp_path`) üzerinde hem `pytest` otomatik testleriyle hem de canlı HTTP istekleriyle doğrulanmıştır.

---

## 1. Test Senaryoları Tablosu (T1 – T14)

| No | Test Girdisi | Beklenen Sonuç | Gerçekleşen Sonuç | Karar | Kanıt / Ekran Görüntüsü |
| :-: | :--- | :--- | :--- | :-: | :--- |
| **T1** | Veri yokken `GET /api/abonelikler` | `200` ve boş dizi `[]` | `200 OK`, `Content-Type: application/json`, gövde `[]` döndü | **GEÇTİ** | `test_t1_veri_yokken_bos_liste`, `05_pytest_ciktisi.png` |
| **T2** | Geçerli kayıt ile `POST /api/abonelikler` (`baslik`, `aciklama`, `bilgi`, `aylik_ucret`) | `201`; yanıtta `id` ve kayıt bilgisi | `201 Created`; yanıtta otomatik `id`, `olusturma` ve tüm alanlar JSON olarak döndü | **GEÇTİ** | `02_post_201_yeni_kayit.png` |
| **T3** | `POST /api/abonelikler` isteğinde `baslik` alanını çıkarın | `400` ve JSON hata mesajı | `400 Bad Request` ve `{"hata": "baslik alanı zorunludur."}` döndü | **GEÇTİ** | `03_hata_400_gecersiz_veri.png` |
| **T4** | `GET /api/abonelikler/9999` (var olmayan id) | `404` | `404 Not Found` ve `{"hata": "id=9999 olan abonelik kaydı bulunamadı."}` döndü | **GEÇTİ** | `04_hata_404_bulunamadi.png` |
| **T5** | `PUT /api/abonelikler/<id>` ile `bilgi` alanını değiştirin, sonra `GET` yapın | `200`; değişiklik `GET` yanıtında görünür | `PUT` `200 OK` döndü; sonraki `GET` yanıtında yeni `bilgi` değeri ve korunan diğer alanlar doğrulandı | **GEÇTİ** | `test_t5_put_guncelleme_ve_get_dogrulama` |
| **T6** | `DELETE /api/abonelikler/<id>` yapın, sonra aynı `id` ile `GET` isteği gönderin | `DELETE 204`; sonraki `GET 404` | Silme işlemi `204 No Content` döndü; ardından aynı `id` için `GET` isteği `404 Not Found` döndü | **GEÇTİ** | `test_t6_delete_ve_sonraki_get_404` |
| **T7** | `?q=cOpIlOt` ve `?q=ÖĞRENCİ` ile başlığın bir parçasını büyük/küçük harf karıştırarak gönderin | Yalnızca eşleşen kayıtlar döner | `200 OK`; hem İngilizce hem Türkçe harflerde yalnızca başlığı eşleşen kayıtlar dizi olarak döndü | **GEÇTİ** | `test_t7_arama_buyuk_kucuk_harf_duyarsiz` |
| **T8** | Sunucuyu durdurup aynı SQLite dosyasıyla yeniden başlatın, `GET /api/abonelikler` gönderin | Önceki kayıtlar korunur | Yeniden başlatma sonrasında SQLite veritabanındaki tüm kayıtlar eksiksiz geri geldi | **GEÇTİ** | `test_t8_yeniden_baslatma_sonrasi_kalicilik` |
| **T9** | Bozuk JSON gövdesiyle (`{"baslik": "Bozuk", aciklama: }`) `POST /api/abonelikler` gönderin | `400` | `400 Bad Request` ve `{"hata": "Geçersiz JSON formatı gönderildi."}` döndü | **GEÇTİ** | `test_t9_bozuk_json_govdesi_400` |
| **T10** | `GET /` (ana ekran isteği) | `200`; API adı ve endpoint listesi | `200 OK`; `api_adi: "SubTrack REST API"` ve 6 uç noktalık `endpoints` dizisi döndü | **GEÇTİ** | `01_get_root_ana_ekran.png` |
| **T11** | Boşluktan oluşan veya 201 karakterlik `baslik` ile `POST /api/abonelikler` | `400` ve JSON hata mesajı | Her iki durumda da `400 Bad Request` döndü | **GEÇTİ** | `test_t11_uzun_veya_bos_baslik_dogrulamasi` |
| **T12** | Geçersiz `aylik_ucret` (`-25` veya boolean `true`) ile `POST /api/abonelikler` | `400` ve JSON hata mesajı | Negatif ücret ve boolean değer `400 Bad Request` ile reddedildi | **GEÇTİ** | `test_t12_gecersiz_aylik_ucret_araligi_ve_tipi` |
| **T13** | Olmayan `id=9999` için `PUT` ve `DELETE` istekleri | `404` ve JSON hata mesajı | Her iki istek de `404 Not Found` ve JSON hata gövdesi döndürdü | **GEÇTİ** | `test_t13_olmayan_kayit_put_ve_delete_404` |
| **T14** | `?q=   ` (yalnızca boşluk) ile `GET /api/abonelikler` | `200` ve tüm kayıtlar döner | `200 OK` ile veritabanındaki tüm kayıtlar eksiksiz döndü | **GEÇTİ** | `test_t14_bos_q_parametresi_tum_kayitlari_dondurur` |

---

## 2. Pytest Çalıştırma Çıktısı (`pytest -v`)

```text
============================= test session starts =============================
platform win32 -- Python 3.15.0rc2, pytest-9.2.0, pluggy-1.7.0
rootdir: BPR281_REST_API
collected 14 items

tests/test_api.py::test_t1_veri_yokken_bos_liste PASSED                  [  7%]
tests/test_api.py::test_t2_gecerli_abonelik_olusturma PASSED             [ 14%]
tests/test_api.py::test_t3_baslik_eksik_post_400 PASSED                  [ 21%]
tests/test_api.py::test_t4_olmayan_id_get_404 PASSED                     [ 28%]
tests/test_api.py::test_t5_put_guncelleme_ve_get_dogrulama PASSED        [ 35%]
tests/test_api.py::test_t6_delete_ve_sonraki_get_404 PASSED              [ 42%]
tests/test_api.py::test_t7_arama_buyuk_kucuk_harf_duyarsiz PASSED        [ 50%]
tests/test_api.py::test_t8_yeniden_baslatma_sonrasi_kalicilik PASSED     [ 57%]
tests/test_api.py::test_t9_bozuk_json_govdesi_400 PASSED                 [ 64%]
tests/test_api.py::test_t10_ana_ekran_tanitim_ve_endpoint_listesi PASSED [ 71%]
tests/test_api.py::test_t11_uzun_veya_bos_baslik_dogrulamasi PASSED      [ 78%]
tests/test_api.py::test_t12_gecersiz_aylik_ucret_araligi_ve_tipi PASSED  [ 85%]
tests/test_api.py::test_t13_olmayan_kayit_put_ve_delete_404 PASSED       [ 92%]
tests/test_api.py::test_t14_bos_q_parametresi_tum_kayitlari_dondurur PASSED [100%]

============================= 14 passed in 0.65s ==============================
```
