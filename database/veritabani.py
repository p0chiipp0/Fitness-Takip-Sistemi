"""
Fitness Takip Sistemi - database/veritabani.py
===============================================
SQLite veritabani baglanti katmani.

Uygulama, proje kokundeki veritabani.db dosyasini kullanir. Tablolar ilk
baglantida otomatik olusturulur.
"""

from __future__ import annotations

import os
import sqlite3
from datetime import date


_PROJE_KOK = os.path.dirname(os.path.dirname(__file__))
DB_DOSYASI = os.environ.get(
    "FITNESS_DB_DOSYASI",
    os.path.join(_PROJE_KOK, "veritabani.db"),
)


def baglan() -> sqlite3.Connection | None:
    """
    SQLite veritabanina baglanti kurar ve gerekli tablolari hazirlar.

    Returns:
        sqlite3.Connection | None: Basariliysa baglanti nesnesi, hata durumunda None.
    """
    try:
        conn = sqlite3.connect(DB_DOSYASI)
        conn.execute("PRAGMA foreign_keys = ON")
        _sema_hazirla(conn)
        return conn
    except sqlite3.Error as e:
        print(f">>> Veritabani Baglanti Hatasi: {e}")
        return None


def _sema_hazirla(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS Sporcular (
            sporcu_id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad TEXT NOT NULL,
            kilo REAL NOT NULL CHECK (kilo > 0),
            boy REAL NOT NULL CHECK (boy > 0)
        );

        CREATE TABLE IF NOT EXISTS Antrenmanlar (
            antrenman_id INTEGER PRIMARY KEY AUTOINCREMENT,
            tur TEXT NOT NULL,
            sure REAL NOT NULL CHECK (sure > 0)
        );

        CREATE TABLE IF NOT EXISTS Takip (
            takip_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sporcu_id INTEGER NOT NULL,
            antrenman_id INTEGER NOT NULL,
            tarih TEXT NOT NULL,
            kalori REAL NOT NULL CHECK (kalori >= 0),
            FOREIGN KEY (sporcu_id)
                REFERENCES Sporcular (sporcu_id)
                ON DELETE CASCADE,
            FOREIGN KEY (antrenman_id)
                REFERENCES Antrenmanlar (antrenman_id)
                ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_sporcular_ad
            ON Sporcular (ad);

        CREATE INDEX IF NOT EXISTS idx_takip_sporcu_tarih
            ON Takip (sporcu_id, tarih);
        """
    )
    conn.commit()


def sporcu_ekle_db(ad: str, kilo: float, boy: float) -> bool:
    """
    Sporcuyu Sporcular tablosuna ekler.

    Returns:
        bool: Basariliysa True, hata durumunda False.
    """
    conn = baglan()
    if conn is None:
        return False

    try:
        with conn:
            conn.execute(
                "INSERT INTO Sporcular (ad, kilo, boy) VALUES (?, ?, ?)",
                (ad, kilo, boy),
            )
        print(f">>> {ad} veritabanina basariyla eklendi.")
        return True
    except sqlite3.Error as e:
        print(f">>> Kayit Hatasi: {e}")
        return False
    finally:
        conn.close()


def sporcu_sil_db(sporcu_ad: str) -> bool:
    """
    Isme gore sporcuyu ve bagli takip/antrenman kayitlarini siler.

    Returns:
        bool: Basariliysa True, hata durumunda False.
    """
    conn = baglan()
    if conn is None:
        return False

    try:
        with conn:
            conn.execute("DELETE FROM Sporcular WHERE ad = ?", (sporcu_ad,))
            _kullanilmayan_antrenmanlari_temizle(conn)
        print(f">>> {sporcu_ad} veritabanindan silindi.")
        return True
    except sqlite3.Error as e:
        print(f">>> Silme Hatasi: {e}")
        return False
    finally:
        conn.close()


def antrenman_ekle_db(
    sporcu_ad: str,
    tur: str,
    sure: float,
    kalori: float,
    tarih: date | str | None = None,
) -> bool:
    """
    Antrenman ve takip kaydini veritabanina ekler.

    Returns:
        bool: Basariliysa True, hata durumunda False.
    """
    conn = baglan()
    if conn is None:
        return False

    if tarih is None:
        tarih_metni = date.today().isoformat()
    elif isinstance(tarih, date):
        tarih_metni = tarih.isoformat()
    else:
        tarih_metni = tarih

    try:
        with conn:
            row = conn.execute(
                "SELECT sporcu_id FROM Sporcular WHERE ad = ? ORDER BY sporcu_id DESC LIMIT 1",
                (sporcu_ad,),
            ).fetchone()
            if row is None:
                print(f">>> HATA: '{sporcu_ad}' adinda sporcu bulunamadi.")
                return False

            cursor = conn.execute(
                "INSERT INTO Antrenmanlar (tur, sure) VALUES (?, ?)",
                (tur, sure),
            )
            antrenman_id = cursor.lastrowid

            conn.execute(
                """
                INSERT INTO Takip (sporcu_id, antrenman_id, tarih, kalori)
                VALUES (?, ?, ?, ?)
                """,
                (row[0], antrenman_id, tarih_metni, kalori),
            )

        print(f">>> {sporcu_ad} icin antrenman kaydi veritabanina eklendi.")
        return True
    except sqlite3.Error as e:
        print(f">>> SQL Hatasi: {e}")
        return False
    finally:
        conn.close()


def sistem_db_senkronize(sistem) -> bool:
    """
    JSON'dan yuklenen uygulama verisini SQLite'a eksik kayitlari ekleyerek tasir.

    Bu islem JSON'u ana kaynak kabul eder ve mevcut SQLite kayitlarini silmez.
    """
    conn = baglan()
    if conn is None:
        return False

    try:
        with conn:
            for sporcu in sistem.tum_sporcular():
                conn.execute(
                    """
                    INSERT OR IGNORE INTO Sporcular (sporcu_id, ad, kilo, boy)
                    VALUES (?, ?, ?, ?)
                    """,
                    (sporcu.sporcu_id, sporcu.ad, sporcu.kilo, sporcu.boy),
                )

                for takip in sporcu.kayitlar:
                    var_olan = conn.execute(
                        """
                        SELECT 1
                        FROM Takip t
                        JOIN Antrenmanlar a
                            ON a.antrenman_id = t.antrenman_id
                        WHERE t.sporcu_id = ?
                          AND t.tarih = ?
                          AND t.kalori = ?
                          AND a.tur = ?
                          AND a.sure = ?
                        LIMIT 1
                        """,
                        (
                            sporcu.sporcu_id,
                            takip.tarih.isoformat(),
                            takip.kalori,
                            takip.antrenman.tur,
                            takip.antrenman.sure,
                        ),
                    ).fetchone()
                    if var_olan:
                        continue

                    cursor = conn.execute(
                        "INSERT INTO Antrenmanlar (tur, sure) VALUES (?, ?)",
                        (takip.antrenman.tur, takip.antrenman.sure),
                    )
                    conn.execute(
                        """
                        INSERT INTO Takip (sporcu_id, antrenman_id, tarih, kalori)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            sporcu.sporcu_id,
                            cursor.lastrowid,
                            takip.tarih.isoformat(),
                            takip.kalori,
                        ),
                    )
        return True
    except sqlite3.Error as e:
        print(f">>> Senkronizasyon Hatasi: {e}")
        return False
    finally:
        conn.close()


def _kullanilmayan_antrenmanlari_temizle(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        DELETE FROM Antrenmanlar
        WHERE antrenman_id NOT IN (
            SELECT antrenman_id FROM Takip
        )
        """
    )
