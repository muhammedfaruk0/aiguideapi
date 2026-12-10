"""SQLite veritabani baglanti yonetimi, sema kurulumu ve abonelik CRUD sorgu katmani."""

from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Any

from flask import current_app, g


def tr_kucuk_harf(metin: Any) -> str:
    """Turkce ve Ingilizce (I/i/İ/ı) karakterlerde tutarli buyuk/kucuk harf duyarsiz donusum yapar."""
    if metin is None:
        return ""
    return (
        str(metin)
        .replace("İ", "i")
        .replace("I", "i")
        .replace("ı", "i")
        .casefold()
    )


def baglanti_olustur(veritabani_yolu: str) -> sqlite3.Connection:
    """Yeni bir SQLite baglantisi acar, Row fabrikasini ve TR_LOWER islevini tanimlar."""
    yol = Path(veritabani_yolu)
    yol.parent.mkdir(parents=True, exist_ok=True)
    baglanti = sqlite3.connect(str(yol))
    baglanti.row_factory = sqlite3.Row
    baglanti.create_function("TR_LOWER", 1, tr_kucuk_harf)
    return baglanti


def get_db() -> sqlite3.Connection:
    """Aktif HTTP istegi boyunca tek bir SQLite baglantisi dondurur."""
    if "db" not in g:
        g.db = baglanti_olustur(current_app.config["DATABASE"])
    return g.db


def close_db(hata: BaseException | None = None) -> None:  # noqa: ARG001
    """Istek tamamlandiginda acik SQLite baglantisini guvenli bicimde kapatir."""
    veritabani = g.pop("db", None)
    if veritabani is not None:
        veritabani.close()


def init_db(app) -> None:
    """schema.sql dosyasini calistirarak tablo yapisini hazirlar ve baglantiyi kapatir."""
    sema_yolu = Path(app.root_path) / "schema.sql"
    sema_sql = sema_yolu.read_text(encoding="utf-8")
    with closing(baglanti_olustur(app.config["DATABASE"])) as baglanti:
        baglanti.executescript(sema_sql)
        baglanti.commit()


def satir_sozluge_cevir(satir: sqlite3.Row | None) -> dict[str, Any] | None:
    """SQLite Row nesnesini JSON uyumlu sozluk yapisina cevirir."""
    if satir is None:
        return None
    return {
        "id": satir["id"],
        "baslik": satir["baslik"],
        "aciklama": satir["aciklama"],
        "bilgi": satir["bilgi"],
        "aylik_ucret": satir["aylik_ucret"],
        "olusturma": satir["olusturma"],
    }


def tum_abonelikleri_getir(arama_sorgusu: str | None = None) -> list[dict[str, Any]]:
    """Tum abonelikleri veya baslikta buyuk/kucuk harf duyarsiz eslesen kayitlari listeler."""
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
            """
            SELECT id, baslik, aciklama, bilgi, aylik_ucret, olusturma
            FROM abonelik
            ORDER BY id ASC
            """
        ).fetchall()

    return [satir_sozluge_cevir(satir) for satir in satirlar if satir is not None]


def abonelik_getir(abonelik_id: int) -> dict[str, Any] | None:
    """Belirtilen id degerine sahip tek bir abonelik kaydini dondurur."""
    veritabani = get_db()
    satir = veritabani.execute(
        """
        SELECT id, baslik, aciklama, bilgi, aylik_ucret, olusturma
        FROM abonelik
        WHERE id = ?
        """,
        (abonelik_id,),
    ).fetchone()
    return satir_sozluge_cevir(satir)


def abonelik_ekle(
    baslik: str,
    aciklama: str,
    bilgi: str,
    aylik_ucret: int | None = None,
) -> dict[str, Any]:
    """Yeni bir dijital abonelik kaydini SQLite veritabanina ekler ve olusan kaydi dondurur."""
    veritabani = get_db()
    imlec = veritabani.execute(
        """
        INSERT INTO abonelik (baslik, aciklama, bilgi, aylik_ucret)
        VALUES (?, ?, ?, ?)
        """,
        (baslik, aciklama, bilgi, aylik_ucret),
    )
    veritabani.commit()
    yeni_kayit = abonelik_getir(int(imlec.lastrowid))
    assert yeni_kayit is not None
    return yeni_kayit


def abonelik_guncelle(
    abonelik_id: int,
    baslik: str,
    aciklama: str,
    bilgi: str,
    aylik_ucret: int | None = None,
) -> dict[str, Any] | None:
    """Mevcut bir abonelik kaydini gunceller; kayit yoksa None dondurur."""
    veritabani = get_db()
    imlec = veritabani.execute(
        """
        UPDATE abonelik
        SET baslik = ?, aciklama = ?, bilgi = ?, aylik_ucret = ?
        WHERE id = ?
        """,
        (baslik, aciklama, bilgi, aylik_ucret, abonelik_id),
    )
    veritabani.commit()
    if imlec.rowcount == 0:
        return None
    return abonelik_getir(abonelik_id)


def abonelik_sil(abonelik_id: int) -> bool:
    """Belirtilen id degerine sahip kaydi siler; silme gerceklestiyse True dondurur."""
    veritabani = get_db()
    imlec = veritabani.execute("DELETE FROM abonelik WHERE id = ?", (abonelik_id,))
    veritabani.commit()
    return imlec.rowcount > 0
