"""SubTrack REST API - Pytest Otomatik Test Paketi (T1 - T14)."""

from pathlib import Path
import sys

import pytest

PROJE_KOKU = Path(__file__).resolve().parent.parent
if str(PROJE_KOKU) not in sys.path:
    sys.path.insert(0, str(PROJE_KOKU))

from app import create_app  # noqa: E402


@pytest.fixture()
def test_veritabani_yolu(tmp_path: Path) -> str:
    """Gercek veriden tamamen ayri gecici bir SQLite test veritabani yolu uretir."""
    return str(tmp_path / "test_abonelikler.db")


@pytest.fixture()
def client(test_veritabani_yolu: str):
    """Test veritabani ile yapilandirilmis Flask test istemcisi olusturur."""
    app = create_app({"TESTING": True, "DATABASE": test_veritabani_yolu})
    with app.test_client() as istemci:
        yield istemci


def test_t1_veri_yokken_bos_liste(client):
    """T1: Veri yokken GET /api/abonelikler 200 ve bos dizi [] dondurmelidir."""
    yanit = client.get("/api/abonelikler")
    assert yanit.status_code == 200
    assert yanit.content_type.startswith("application/json")
    assert yanit.get_json() == []


def test_t2_gecerli_abonelik_olusturma(client):
    """T2: Gecerli kayit ile POST /api/abonelikler 201, id ve kayit bilgisini dondurmelidir."""
    yeni_abonelik = {
        "baslik": "Spotify Premium Öğrenci",
        "aciklama": "Reklamsız müzik ve çevrimdışı dinleme sunan öğrenci aboneliği.",
        "bilgi": "Müzik & Medya · Öğrenci Planı",
        "aylik_ucret": 55,
    }
    yanit = client.post("/api/abonelikler", json=yeni_abonelik)
    assert yanit.status_code == 201
    assert yanit.content_type.startswith("application/json")

    veri = yanit.get_json()
    assert veri["id"] == 1
    assert veri["baslik"] == "Spotify Premium Öğrenci"
    assert veri["aciklama"] == yeni_abonelik["aciklama"]
    assert veri["bilgi"] == "Müzik & Medya · Öğrenci Planı"
    assert veri["aylik_ucret"] == 55
    assert "olusturma" in veri and veri["olusturma"]


def test_t3_baslik_eksik_post_400(client):
    """T3: POST isteginde baslik alani eksikse 400 ve JSON hata mesaji donmelidir."""
    eksik_veri = {
        "aciklama": "Başlığı olmayan geçersiz abonelik denemesi.",
        "bilgi": "Bulut Depolama",
    }
    yanit = client.post("/api/abonelikler", json=eksik_veri)
    assert yanit.status_code == 400
    assert yanit.content_type.startswith("application/json")
    veri = yanit.get_json()
    assert "hata" in veri
    assert "baslik" in veri["hata"]


def test_t4_olmayan_id_get_404(client):
    """T4: Var olmayan id icin GET /api/abonelikler/9999 istegi 404 dondurmelidir."""
    yanit = client.get("/api/abonelikler/9999")
    assert yanit.status_code == 404
    assert yanit.content_type.startswith("application/json")
    veri = yanit.get_json()
    assert "hata" in veri


def test_t5_put_guncelleme_ve_get_dogrulama(client):
    """T5: PUT ile alan guncellendiginde 200 donmeli ve degisiklik GET yanitinda gorunmelidir."""
    olustur = client.post(
        "/api/abonelikler",
        json={
            "baslik": "iCloud+ 200 GB",
            "aciklama": "Cihaz yedekleme ve bulut depolama paketi.",
            "bilgi": "Bulut Depolama · Bireysel",
            "aylik_ucret": 130,
        },
    )
    abonelik_id = olustur.get_json()["id"]

    guncelle = client.put(
        f"/api/abonelikler/{abonelik_id}",
        json={"bilgi": "Bulut Depolama · Aile Paylaşımlı"},
    )
    assert guncelle.status_code == 200
    assert guncelle.get_json()["bilgi"] == "Bulut Depolama · Aile Paylaşımlı"
    assert guncelle.get_json()["baslik"] == "iCloud+ 200 GB"

    kontrol = client.get(f"/api/abonelikler/{abonelik_id}")
    assert kontrol.status_code == 200
    assert kontrol.get_json()["bilgi"] == "Bulut Depolama · Aile Paylaşımlı"
    assert kontrol.get_json()["aylik_ucret"] == 130


def test_t6_delete_ve_sonraki_get_404(client):
    """T6: DELETE 204 dondurmeli; ayni id ile sonraki GET istegi 404 dondurmelidir."""
    olustur = client.post(
        "/api/abonelikler",
        json={
            "baslik": "Vercel Pro Cloud",
            "aciklama": "Web uygulaması dağıtım ve bulut barındırma servisi.",
            "bilgi": "Bulut Barındırma",
        },
    )
    abonelik_id = olustur.get_json()["id"]

    sil_yanit = client.delete(f"/api/abonelikler/{abonelik_id}")
    assert sil_yanit.status_code == 204

    get_yanit = client.get(f"/api/abonelikler/{abonelik_id}")
    assert get_yanit.status_code == 404


def test_t7_arama_buyuk_kucuk_harf_duyarsiz(client):
    """T7: ?q= parametresi ile buyuk/kucuk harf karisik aramada yalnizca eslesenler donmelidir."""
    client.post(
        "/api/abonelikler",
        json={
            "baslik": "GitHub Copilot Pro",
            "aciklama": "Geliştirici aboneliği.",
            "bilgi": "Yazılım",
        },
    )
    client.post(
        "/api/abonelikler",
        json={
            "baslik": "Spotify Öğrenci Paketi",
            "aciklama": "Müzik yayın servisi.",
            "bilgi": "Medya",
        },
    )

    yanit_en = client.get("/api/abonelikler?q=cOpIlOt")
    assert yanit_en.status_code == 200
    sonuc_en = yanit_en.get_json()
    assert len(sonuc_en) == 1
    assert sonuc_en[0]["baslik"] == "GitHub Copilot Pro"

    yanit_tr = client.get("/api/abonelikler?q=ÖĞRENCİ")
    assert yanit_tr.status_code == 200
    sonuc_tr = yanit_tr.get_json()
    assert len(sonuc_tr) == 1
    assert sonuc_tr[0]["baslik"] == "Spotify Öğrenci Paketi"


def test_t8_yeniden_baslatma_sonrasi_kalicilik(test_veritabani_yolu: str):
    """T8: Uygulama yeniden baslatildiginda SQLite uzerindeki onceki kayitlar korunmalidir."""
    ilk_uygulama = create_app({"TESTING": True, "DATABASE": test_veritabani_yolu})
    with ilk_uygulama.test_client() as ilk_istemci:
        yanit = ilk_istemci.post(
            "/api/abonelikler",
            json={
                "baslik": "YouTube Premium Öğrenci",
                "aciklama": "Reklamsız video ve eğitim içerikleri aboneliği.",
                "bilgi": "Video & Eğitim",
                "aylik_ucret": 75,
            },
        )
        assert yanit.status_code == 201

    ikinci_uygulama = create_app({"TESTING": True, "DATABASE": test_veritabani_yolu})
    with ikinci_uygulama.test_client() as ikinci_istemci:
        liste = ikinci_istemci.get("/api/abonelikler")
        assert liste.status_code == 200
        kayitlar = liste.get_json()
        assert len(kayitlar) == 1
        assert kayitlar[0]["baslik"] == "YouTube Premium Öğrenci"


def test_t9_bozuk_json_govdesi_400(client):
    """T9: Bozuk JSON govdesiyle POST istegi gonderildiginde 400 ve JSON hata donmelidir."""
    yanit = client.post(
        "/api/abonelikler",
        data='{"baslik": "Bozuk Kayit", aciklama: }',
        content_type="application/json",
    )
    assert yanit.status_code == 400
    assert yanit.content_type.startswith("application/json")
    assert "hata" in yanit.get_json()


def test_t10_ana_ekran_tanitim_ve_endpoint_listesi(client):
    """T10: GET / istegi 200 durum kodu ile API adini ve endpoint listesini dondurmelidir."""
    yanit = client.get("/")
    assert yanit.status_code == 200
    assert yanit.content_type.startswith("application/json")
    veri = yanit.get_json()
    assert veri["api_adi"] == "SubTrack REST API"
    assert isinstance(veri["endpoints"], list)
    assert len(veri["endpoints"]) >= 6


def test_t11_uzun_veya_bos_baslik_dogrulamasi(client):
    """T11: Yalnizca bosluk iceren veya 200 karakteri asan baslik 400 dondurmelidir."""
    bos_baslik = client.post(
        "/api/abonelikler",
        json={"baslik": "   ", "aciklama": "Açıklama", "bilgi": "Bilgi"},
    )
    assert bos_baslik.status_code == 400

    uzun_baslik = client.post(
        "/api/abonelikler",
        json={"baslik": "A" * 201, "aciklama": "Açıklama", "bilgi": "Bilgi"},
    )
    assert uzun_baslik.status_code == 400


def test_t12_gecersiz_aylik_ucret_araligi_ve_tipi(client):
    """T12: Negatif, sinir ustu veya boolean aylik_ucret degeri 400 dondurmelidir."""
    negatif_ucret = client.post(
        "/api/abonelikler",
        json={
            "baslik": "Hatalı Paket",
            "aciklama": "Açıklama",
            "bilgi": "Kategori",
            "aylik_ucret": -25,
        },
    )
    assert negatif_ucret.status_code == 400

    boolean_ucret = client.post(
        "/api/abonelikler",
        json={
            "baslik": "Bool Paket",
            "aciklama": "Açıklama",
            "bilgi": "Kategori",
            "aylik_ucret": True,
        },
    )
    assert boolean_ucret.status_code == 400


def test_t13_olmayan_kayit_put_ve_delete_404(client):
    """T13: Var olmayan id icin PUT ve DELETE istekleri 404 JSON hatasi dondurmelidir."""
    put_yanit = client.put("/api/abonelikler/9999", json={"bilgi": "Yeni Plan"})
    assert put_yanit.status_code == 404
    assert "hata" in put_yanit.get_json()

    del_yanit = client.delete("/api/abonelikler/9999")
    assert del_yanit.status_code == 404
    assert "hata" in del_yanit.get_json()


def test_t14_bos_q_parametresi_tum_kayitlari_dondurur(client):
    """T14: ?q= bos veya yalnizca bosluk oldugunda tum kayitlar donmelidir."""
    client.post(
        "/api/abonelikler",
        json={"baslik": "Servis 1", "aciklama": "Açıklama 1", "bilgi": "Plan 1"},
    )
    client.post(
        "/api/abonelikler",
        json={"baslik": "Servis 2", "aciklama": "Açıklama 2", "bilgi": "Plan 2"},
    )
    yanit = client.get("/api/abonelikler?q=   ")
    assert yanit.status_code == 200
    assert len(yanit.get_json()) == 2
