"""Ornek dijital abonelik ve bulut servis kayitlarini SQLite veritabanina yukler."""

from contextlib import closing
from pathlib import Path

from app import create_app
import db

ORNEK_ABONELIKLER = [
    (
        "Spotify Premium Öğrenci",
        "Üniversite öğrencilerine özel indirimli aylık abonelik; reklamsız müzik dinleme, çevrimdışı indirme ve yüksek ses kalitesi sunar.",
        "Müzik & Medya · 55 ₺ / Ay",
        55,
    ),
    (
        "GitHub Copilot Pro",
        "Kod editörü içinde gerçek zamanlı kod tamamlama, çok dosyalı düzenleme ve sohbet desteği sağlayan bulut tabanlı geliştirici aboneliği.",
        "Yazılım Geliştirme · 350 ₺ / Ay",
        350,
    ),
    (
        "iCloud+ 200 GB",
        "Fotoğraflar, ders notları ve cihaz yedeklemeleri için otomatik bulut senkronizasyonu ile özel e-posta gizleme özellikleri sağlar.",
        "Bulut Depolama · 130 ₺ / Ay",
        130,
    ),
    (
        "YouTube Premium Öğrenci",
        "Ders videoları ve teknik içeriklerde reklamsız izleme, arka planda oynatma ve YouTube Music erişimi sunan dijital abonelik.",
        "Video & Eğitim · 75 ₺ / Ay",
        75,
    ),
    (
        "Vercel Pro Cloud",
        "Modern web uygulamaları ve API projeleri için otomatik Git dağıtımı, özel alan adı yönetimi ve kenar ağ (edge) performansı sunar.",
        "Bulut Barındırma · 680 ₺ / Ay",
        680,
    ),
    (
        "Notion Plus Eğitim",
        "Proje takibi, ders veritabanları, ekip ortak çalışma alanları ve sınırsız blok geçmişi sunan bulut tabanlı çalışma alanı aboneliği.",
        "Üretkenlik & Not · Öğrenci Ücretsiz",
        0,
    ),
]


def veritabanini_doldur() -> None:
    """Veritabani semasini kurar ve ornek dijital abonelik kayitlarini ekler."""
    app = create_app()
    db_yolu = app.config["DATABASE"]
    sema_sql = (Path(app.root_path) / "schema.sql").read_text(encoding="utf-8")

    with closing(db.baglanti_olustur(db_yolu)) as baglanti:
        baglanti.executescript(sema_sql)
        baglanti.execute("DELETE FROM abonelik")
        baglanti.execute("DELETE FROM sqlite_sequence WHERE name = 'abonelik'")
        baglanti.executemany(
            """
            INSERT INTO abonelik (baslik, aciklama, bilgi, aylik_ucret)
            VALUES (?, ?, ?, ?)
            """,
            ORNEK_ABONELIKLER,
        )
        baglanti.commit()

    print(f"Başarılı: {len(ORNEK_ABONELIKLER)} örnek abonelik '{db_yolu}' veritabanına yüklendi.")


if __name__ == "__main__":
    veritabanini_doldur()
