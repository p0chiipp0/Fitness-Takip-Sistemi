"""
Fitness Takip Sistemi - sistemi.py
===================================
Nesne Tabanlı Programlama prensiplerine uygun olarak tasarlanmış
Fitness Takip Sistemi iş mantığı modülü.

Sınıflar:
    - Sporcu   : Kullanıcı bilgilerini ve ilerleme kayıtlarını yönetir
    - Antrenman: Antrenman türü, süresi ve detaylarını tutar
    - Takip    : Belirli bir günün takip kaydını (tarih + kalori) saklar
"""

import json
import os
from datetime import date, datetime

# Proje kökünden data/ klasörüne mutlak yol
_PROJE_KOK = os.path.dirname(os.path.dirname(__file__))
_VARSAYILAN_DOSYA = os.path.join(_PROJE_KOK, "data", "fitness_verisi.json")


# ─────────────────────────────────────────────
#  SPORCU SINIFI
# ─────────────────────────────────────────────
class Sporcu:
    """
    Bir sporcuyu temsil eden sınıf.

    Attributes:
        sporcu_id (int)   : Benzersiz sporcu kimliği
        ad        (str)   : Sporcunun adı
        kilo      (float) : Kilogram cinsinden ağırlık
        boy       (float) : Santimetre cinsinden boy
        kayitlar  (list)  : Takip nesnelerinden oluşan ilerleme listesi
    """

    _id_sayaci = 1  # Sınıf değişkeni – otomatik ID üretimi

    def __init__(self, ad: str, kilo: float, boy: float):
        if not ad.strip():
            raise ValueError("Sporcu adı boş bırakılamaz.")
        if kilo <= 0:
            raise ValueError("Kilo 0'dan büyük olmalıdır.")
        if boy <= 0:
            raise ValueError("Boy 0'dan büyük olmalıdır.")

        self.sporcu_id: int        = Sporcu._id_sayaci
        self.ad:        str        = ad.strip()
        self.kilo:      float      = kilo
        self.boy:       float      = boy
        self.kayitlar:  list       = []          # list veri yapısı
        Sporcu._id_sayaci += 1

    # ── Temel metodlar ──────────────────────────────────────────────────

    def ilerleme_kaydet(self, antrenman: "Antrenman", kalori: float,
                        tarih: date | None = None) -> "Takip":
        """
        Belirtilen antrenman için bir Takip nesnesi oluşturur ve
        sporcunun kayıtlarına ekler.

        Args:
            antrenman (Antrenman): Yapılan antrenman
            kalori    (float)    : Yakılan kalori miktarı
            tarih     (date)     : Kayıt tarihi; verilmezse bugün

        Returns:
            Takip: Oluşturulan takip nesnesi
        """
        if tarih is None:
            tarih = date.today()
        yeni_kayit = Takip(tarih=tarih, kalori=kalori, antrenman=antrenman)
        self.kayitlar.append(yeni_kayit)
        return yeni_kayit

    def vucut_kitle_indeksi(self) -> float:
        """BMI = kilo / (boy_metre²) formülüyle hesaplar."""
        boy_m = self.boy / 100
        return round(self.kilo / (boy_m ** 2), 2)

    def toplam_kalori(self) -> float:
        """Kayıtlardaki toplam yakılan kaloriyi döndürür."""
        return sum(k.kalori for k in self.kayitlar)

    def ozet(self) -> dict:
        """Sporcunun özet bilgilerini dictionary olarak döndürür."""
        return {
            "ID"              : self.sporcu_id,
            "Ad"              : self.ad,
            "Kilo (kg)"       : self.kilo,
            "Boy (cm)"        : self.boy,
            "BMI"             : self.vucut_kitle_indeksi(),
            "Kayıt Sayısı"    : len(self.kayitlar),
            "Toplam Kalori"   : self.toplam_kalori(),
        }

    def __repr__(self) -> str:
        return f"Sporcu(id={self.sporcu_id}, ad='{self.ad}')"


# ─────────────────────────────────────────────
#  ANTRENMAN SINIFI
# ─────────────────────────────────────────────
class Antrenman:
    """
    Bir antrenmanı temsil eden sınıf.

    Attributes:
        antrenman_id (int)   : Benzersiz antrenman kimliği
        tur          (str)   : Antrenman türü (ör. 'Koşu', 'Yüzme')
        sure         (float) : Dakika cinsinden süre
    """

    # Desteklenen antrenman türleri → dictionary veri yapısı
    TURLER: dict = {
        "Koşu"         : "Kardiyovasküler",
        "Yüzme"        : "Kardiyovasküler",
        "Bisiklet"     : "Kardiyovasküler",
        "Ağırlık"      : "Kuvvet",
        "Pilates"      : "Esneklik",
        "Yoga"         : "Esneklik",
        "HIIT"         : "Yoğun Interval",
        "Yürüyüş"      : "Düşük Yoğunluk",
    }

    _id_sayaci = 1

    def __init__(self, tur: str, sure: float):
        if tur not in Antrenman.TURLER:
            raise ValueError(f"Geçersiz antrenman türü: '{tur}'. "
                             f"Geçerli türler: {list(Antrenman.TURLER)}")
        if sure <= 0:
            raise ValueError("Antrenman süresi 0'dan büyük olmalıdır.")

        self.antrenman_id: int   = Antrenman._id_sayaci
        self.tur:          str   = tur
        self.sure:         float = sure          # dakika
        Antrenman._id_sayaci += 1

    @property
    def kategori(self) -> str:
        """Antrenman kategorisini döndürür."""
        return Antrenman.TURLER[self.tur]

    def sure_saat(self) -> float:
        """Süreyi saat cinsinden döndürür."""
        return round(self.sure / 60, 2)

    def __repr__(self) -> str:
        return f"Antrenman(id={self.antrenman_id}, tur='{self.tur}', sure={self.sure}dk)"


# ─────────────────────────────────────────────
#  TAKİP SINIFI
# ─────────────────────────────────────────────
class Takip:
    """
    Belirli bir güne ait takip kaydını temsil eden sınıf.

    Attributes:
        tarih      (date)      : Kaydın tarihi
        kalori     (float)     : Yakılan kalori miktarı
        antrenman  (Antrenman) : İlgili antrenman nesnesi
    """

    def __init__(self, tarih: date, kalori: float, antrenman: Antrenman):
        if kalori < 0:
            raise ValueError("Kalori negatif olamaz.")

        self.tarih:     date      = tarih
        self.kalori:    float     = kalori
        self.antrenman: Antrenman = antrenman

    def gunluk_ozet(self) -> dict:
        """Takip kaydının özetini dictionary olarak döndürür."""
        return {
            "Tarih"          : self.tarih.strftime("%d.%m.%Y"),
            "Antrenman"      : self.antrenman.tur,
            "Kategori"       : self.antrenman.kategori,
            "Süre (dk)"      : self.antrenman.sure,
            "Yakılan Kalori" : self.kalori,
        }

    def __repr__(self) -> str:
        return (f"Takip(tarih={self.tarih}, "
                f"kalori={self.kalori}, "
                f"antrenman='{self.antrenman.tur}')")


# ─────────────────────────────────────────────
#  FITNESS TAKİP SİSTEMİ  (Yönetici Sınıf)
# ─────────────────────────────────────────────
class FitnessTakipSistemi:
    """
    Tüm sporcu ve antrenman verilerini merkezi olarak yöneten sınıf.

    Attributes:
        sporcular   (dict): sporcu_id → Sporcu eşlemesi
        antrenmanlar(list): Kayıtlı tüm Antrenman nesneleri
    """

    VARSAYILAN_DOSYA = _VARSAYILAN_DOSYA

    def __init__(self, dosya_yolu: str = None):
        if dosya_yolu is None:
            dosya_yolu = _VARSAYILAN_DOSYA
        self.sporcular:    dict = {}   # dictionary: id → Sporcu
        self.antrenmanlar: list = []   # list: Antrenman nesneleri
        self.dosya_yolu:   str  = dosya_yolu

    # ── Sporcu işlemleri ────────────────────────────────────────────────

    def sporcu_ekle(self, ad: str, kilo: float, boy: float) -> Sporcu:
        yeni = Sporcu(ad=ad, kilo=kilo, boy=boy)
        self.sporcular[yeni.sporcu_id] = yeni
        return yeni

    def sporcu_bul(self, sporcu_id: int) -> Sporcu | None:
        return self.sporcular.get(sporcu_id)

    def sporcu_sil(self, sporcu_id: int) -> bool:
        if sporcu_id in self.sporcular:
            del self.sporcular[sporcu_id]
            return True
        return False

    def tum_sporcular(self) -> list:
        return list(self.sporcular.values())

    # ── Antrenman işlemleri ─────────────────────────────────────────────

    def antrenman_olustur(self, tur: str, sure: float) -> Antrenman:
        a = Antrenman(tur=tur, sure=sure)
        self.antrenmanlar.append(a)
        return a

    # ── Raporlama ───────────────────────────────────────────────────────

    def haftalik_rapor(self, sporcu_id: int) -> list:
        """Son 7 güne ait Takip kayıtlarını döndürür."""
        sporcu = self.sporcu_bul(sporcu_id)
        if sporcu is None:
            return []
        bugun = date.today()
        return [
            k for k in sporcu.kayitlar
            if 0 <= (bugun - k.tarih).days <= 6
        ]

    def en_aktif_sporcu(self) -> Sporcu | None:
        """En fazla kayıt sayısına sahip sporcuyu döndürür."""
        if not self.sporcular:
            return None
        return max(self.sporcular.values(), key=lambda s: len(s.kayitlar))

    # ── Kalıcı depolama ─────────────────────────────────────────────────

    def kaydet(self) -> None:
        """
        Tüm sporcu ve antrenman verilerini JSON dosyasına yazar.
        Dosya yoksa otomatik olarak oluşturulur.
        """
        veri = {
            "sporcu_id_sayaci"    : Sporcu._id_sayaci,
            "antrenman_id_sayaci" : Antrenman._id_sayaci,
            "sporcular": [
                {
                    "sporcu_id": s.sporcu_id,
                    "ad"       : s.ad,
                    "kilo"     : s.kilo,
                    "boy"      : s.boy,
                    "kayitlar" : [
                        {
                            "tarih"         : k.tarih.isoformat(),
                            "kalori"        : k.kalori,
                            "antrenman_tur" : k.antrenman.tur,
                            "antrenman_sure": k.antrenman.sure,
                        }
                        for k in s.kayitlar
                    ],
                }
                for s in self.sporcular.values()
            ],
        }
        with open(self.dosya_yolu, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=2)

    def yukle(self) -> bool:
        """
        JSON dosyasından verileri okuyarak belleğe yükler.
        Dosya yoksa sessizce False döner (ilk çalıştırma).

        Returns:
            bool: Yükleme başarılı ise True, dosya yoksa False
        """
        if not os.path.exists(self.dosya_yolu):
            return False

        with open(self.dosya_yolu, "r", encoding="utf-8") as f:
            veri = json.load(f)

        self.sporcular    = {}
        self.antrenmanlar = []
        sonraki_antrenman_id = 1

        for s_veri in veri.get("sporcular", []):
            # Sporcu nesnesini manuel oluştur (ID'yi dışarıdan atayabilmek için)
            sporcu           = object.__new__(Sporcu)
            sporcu.sporcu_id = s_veri["sporcu_id"]
            sporcu.ad        = s_veri["ad"]
            sporcu.kilo      = s_veri["kilo"]
            sporcu.boy       = s_veri["boy"]
            sporcu.kayitlar  = []

            for k_veri in s_veri.get("kayitlar", []):
                antrenman = object.__new__(Antrenman)
                antrenman.antrenman_id = sonraki_antrenman_id
                antrenman.tur          = k_veri["antrenman_tur"]
                antrenman.sure         = k_veri["antrenman_sure"]
                sonraki_antrenman_id  += 1

                takip           = object.__new__(Takip)
                takip.tarih     = date.fromisoformat(k_veri["tarih"])
                takip.kalori    = k_veri["kalori"]
                takip.antrenman = antrenman

                sporcu.kayitlar.append(takip)
                self.antrenmanlar.append(antrenman)

            self.sporcular[sporcu.sporcu_id] = sporcu

        Sporcu._id_sayaci = (
            max(self.sporcular.keys(), default=0) + 1
        )
        Antrenman._id_sayaci = sonraki_antrenman_id

        return True
