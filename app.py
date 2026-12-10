"""SubTrack REST API Uygulamasi - Dijital Abonelik ve Bulut Gider Servisi."""

import json
import os
from pathlib import Path
from typing import Any

from flask import Flask, Response, jsonify, request
from werkzeug.exceptions import HTTPException

import db

MINIMUM_AYLIK_UCRET = 0
MAKSIMUM_AYLIK_UCRET = 50000
MAKSIMUM_BASLIK_UZUNLUGU = 200
GUNCEL_ALANLAR = {"baslik", "aciklama", "bilgi", "aylik_ucret"}


def istek_json_oku() -> tuple[dict[str, Any] | None, str | None]:
    """HTTP istek govdesini JSON nesnesi (dict) olarak ayristirir ve dogrular."""
    ham_govde = request.get_data(as_text=True)
    if not ham_govde or not ham_govde.strip():
        return None, "İstek gövdesi boş olamaz; geçerli bir JSON nesnesi gönderilmelidir."

    try:
        veri = json.loads(ham_govde)
    except json.JSONDecodeError:
        return None, "Geçersiz JSON formatı gönderildi."

    if not isinstance(veri, dict):
        return None, "JSON gövdesi bir nesne (object) olmalıdır."

    return veri, None


def aylik_ucret_dogrula(deger: Any) -> tuple[int | None, str | None]:
    """İstege bagli aylik_ucret alaninin tipini ve gecerli tutar araligini kontrol eder."""
    if deger is None:
        return None, None

    if isinstance(deger, bool) or not isinstance(deger, int):
        return None, "aylik_ucret alanı tam sayı (integer) olmalıdır."

    if deger < MINIMUM_AYLIK_UCRET or deger > MAKSIMUM_AYLIK_UCRET:
        return (
            None,
            f"aylik_ucret alanı {MINIMUM_AYLIK_UCRET} ile {MAKSIMUM_AYLIK_UCRET} TL arasında olmalıdır.",
        )

    return deger, None


def abonelik_verisi_dogrula(veri: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    """POST istekleri icin zorunlu ve istege bagli alanlari dogrular."""
    if "baslik" not in veri:
        return None, "baslik alanı zorunludur."
    if not isinstance(veri["baslik"], str) or not veri["baslik"].strip():
        return None, "baslik alanı boş bırakılamaz ve metin olmalıdır."
    baslik = veri["baslik"].strip()
    if len(baslik) > MAKSIMUM_BASLIK_UZUNLUGU:
        return None, f"baslik alanı en fazla {MAKSIMUM_BASLIK_UZUNLUGU} karakter olabilir."

    if "aciklama" not in veri:
        return None, "aciklama alanı zorunludur."
    if not isinstance(veri["aciklama"], str) or not veri["aciklama"].strip():
        return None, "aciklama alanı boş bırakılamaz ve metin olmalıdır."
    aciklama = veri["aciklama"].strip()

    if "bilgi" not in veri:
        return None, "bilgi alanı zorunludur."
    if not isinstance(veri["bilgi"], str) or not veri["bilgi"].strip():
        return None, "bilgi alanı boş bırakılamaz ve metin olmalıdır."
    bilgi = veri["bilgi"].strip()

    aylik_ucret, ucret_hatasi = aylik_ucret_dogrula(veri.get("aylik_ucret"))
    if ucret_hatasi:
        return None, ucret_hatasi

    return {
        "baslik": baslik,
        "aciklama": aciklama,
        "bilgi": bilgi,
        "aylik_ucret": aylik_ucret,
    }, None


def guncelleme_verisi_dogrula(
    veri: dict[str, Any],
    mevcut: dict[str, Any],
) -> tuple[dict[str, Any] | None, str | None]:
    """PUT istekleri icin gelen alanlari dogrular ve mevcut kayit tutarliligini korur."""
    if not veri:
        return None, "Güncelleme için en az bir geçerli alan gönderilmelidir."

    ortak_alanlar = GUNCEL_ALANLAR.intersection(veri.keys())
    if not ortak_alanlar:
        return (
            None,
            "Güncellenebilir geçerli bir alan bulunamadı (baslik, aciklama, bilgi, aylik_ucret).",
        )

    birlesik_veri = {
        "baslik": veri["baslik"] if "baslik" in veri else mevcut["baslik"],
        "aciklama": veri["aciklama"] if "aciklama" in veri else mevcut["aciklama"],
        "bilgi": veri["bilgi"] if "bilgi" in veri else mevcut["bilgi"],
        "aylik_ucret": veri["aylik_ucret"] if "aylik_ucret" in veri else mevcut["aylik_ucret"],
    }
    return abonelik_verisi_dogrula(birlesik_veri)


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Flask uygulamasini yapilandirir, veritabanini hazirlar ve rotalari kaydeder."""
    app = Flask(__name__)
    app.json.ensure_ascii = False

    varsayilan_db = str(Path(app.root_path) / "data" / "abonelikler.db")
    app.config.from_mapping(
        DATABASE=os.environ.get("SUBTRACK_DB_PATH", varsayilan_db),
        TESTING=False,
    )

    if test_config is not None:
        app.config.update(test_config)

    app.teardown_appcontext(db.close_db)
    db.init_db(app)

    @app.get("/")
    def ana_ekran():
        """API tanitim bilgisini ve tum endpoint listesini JSON olarak dondurur."""
        return (
            jsonify(
                {
                    "api_adi": "SubTrack REST API",
                    "surum": "1.0.0",
                    "kaynak": "abonelik (Dijital Abonelik ve Bulut Gider Rehberi)",
                    "hedef_kullanici": (
                        "Bu REST API, öğrencilerin, yazılımcıların ve bireysel kullanıcıların "
                        "dijital abonelik servislerini ve aylık bulut giderlerini kategorilerine "
                        "göre sorgulayıp yönetebildiği istemci uygulamalara yapılandırılmış JSON veri hizmeti sunar."
                    ),
                    "endpoints": [
                        {
                            "yontem": "GET",
                            "yol": "/",
                            "aciklama": "API tanıtımı ve endpoint listesi (ana ekran)",
                            "basari_kodu": 200,
                        },
                        {
                            "yontem": "GET",
                            "yol": "/api/abonelikler",
                            "aciklama": "Tüm kayıtlar; ?q= parametresi ile başlıkta arama",
                            "basari_kodu": 200,
                        },
                        {
                            "yontem": "GET",
                            "yol": "/api/abonelikler/<id>",
                            "aciklama": "Belirtilen id değerine sahip tek abonelik kaydı",
                            "basari_kodu": 200,
                            "hata_kodlari": [404],
                        },
                        {
                            "yontem": "POST",
                            "yol": "/api/abonelikler",
                            "aciklama": "Yeni dijital abonelik kaydı oluşturma",
                            "basari_kodu": 201,
                            "hata_kodlari": [400],
                        },
                        {
                            "yontem": "PUT",
                            "yol": "/api/abonelikler/<id>",
                            "aciklama": "Mevcut dijital abonelik kaydını güncelleme",
                            "basari_kodu": 200,
                            "hata_kodlari": [400, 404],
                        },
                        {
                            "yontem": "DELETE",
                            "yol": "/api/abonelikler/<id>",
                            "aciklama": "Belirtilen id değerine sahip abonelik kaydını silme",
                            "basari_kodu": 204,
                            "hata_kodlari": [404],
                        },
                    ],
                }
            ),
            200,
        )

    @app.get("/api/abonelikler")
    def abonelikleri_listele():
        """Tum abonelikleri veya ?q= sorgusuyla baslikta eslesen kayitlari dizi olarak dondurur."""
        arama = request.args.get("q", "")
        kayitlar = db.tum_abonelikleri_getir(arama)
        return jsonify(kayitlar), 200

    @app.get("/api/abonelikler/<int:abonelik_id>")
    def tek_abonelik_getir(abonelik_id: int):
        """Tek bir abonelik kaydini getirir; yoksa 404 dondurur."""
        kayit = db.abonelik_getir(abonelik_id)
        if kayit is None:
            return jsonify({"hata": f"id={abonelik_id} olan abonelik kaydı bulunamadı."}), 404
        return jsonify(kayit), 200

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

    @app.put("/api/abonelikler/<int:abonelik_id>")
    def abonelik_guncelle_route(abonelik_id: int):
        """Mevcut bir abonelik kaydini dogrulayarak gunceller (200, 400 veya 404)."""
        veri, json_hatasi = istek_json_oku()
        if json_hatasi is not None or veri is None:
            return jsonify({"hata": json_hatasi}), 400

        mevcut = db.abonelik_getir(abonelik_id)
        if mevcut is None:
            return jsonify({"hata": f"id={abonelik_id} olan abonelik kaydı bulunamadı."}), 404

        temiz_veri, dogrulama_hatasi = guncelleme_verisi_dogrula(veri, mevcut)
        if dogrulama_hatasi is not None or temiz_veri is None:
            return jsonify({"hata": dogrulama_hatasi}), 400

        guncel_kayit = db.abonelik_guncelle(
            abonelik_id=abonelik_id,
            baslik=temiz_veri["baslik"],
            aciklama=temiz_veri["aciklama"],
            bilgi=temiz_veri["bilgi"],
            aylik_ucret=temiz_veri["aylik_ucret"],
        )
        return jsonify(guncel_kayit), 200

    @app.delete("/api/abonelikler/<int:abonelik_id>")
    def abonelik_sil_route(abonelik_id: int):
        """Belirtilen id degerine sahip abonelik kaydini siler (204 veya 404)."""
        silindi = db.abonelik_sil(abonelik_id)
        if not silindi:
            return jsonify({"hata": f"id={abonelik_id} olan abonelik kaydı bulunamadı."}), 404
        return Response(response="", status=204, mimetype="application/json")

    @app.errorhandler(400)
    def hatali_istek(hata):  # noqa: ARG001
        return jsonify({"hata": "Geçersiz istek gönderildi."}), 400

    @app.errorhandler(404)
    def bulunamadi(hata):  # noqa: ARG001
        return jsonify({"hata": "İstenen uç nokta veya kayıt bulunamadı."}), 404

    @app.errorhandler(405)
    def yontem_izin_verilmedi(hata):  # noqa: ARG001
        return jsonify({"hata": "Bu uç nokta için kullanılan HTTP yöntemi desteklenmiyor."}), 405

    @app.errorhandler(Exception)
    def beklenmeyen_hata(hata: Exception):
        if isinstance(hata, HTTPException):
            return jsonify({"hata": hata.description}), hata.code
        return jsonify({"hata": "Sunucu tarafında beklenmeyen bir hata oluştu."}), 500

    return app


if __name__ == "__main__":
    uygulama = create_app()
    port = int(os.environ.get("PORT", 5001))
    uygulama.run(host="127.0.0.1", port=port, debug=False)
