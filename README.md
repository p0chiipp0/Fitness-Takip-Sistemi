# 💪 Fitness Takip Sistemi

Tkinter tabanlı masaüstü fitness takip uygulaması.

## Klasör Yapısı

```
fitness_takip/
│
├── main.py                  ← Uygulamayı başlat (buradan çalıştır)
│
├── core/
│   ├── __init__.py
│   └── sistemi.py           ← İş mantığı: Sporcu, Antrenman, Takip, FitnessTakipSistemi
│
├── database/
│   ├── __init__.py
│   └── veritabani.py        ← SQLite bağlantı katmanı
│
├── ui/
│   ├── __init__.py
│   └── gui.py               ← Tkinter arayüzü
│
└── data/
    └── fitness_verisi.json  ← Kalıcı JSON kaydı (otomatik yönetilir)
```

## Çalıştırma

```bash
python main.py
```

## Veritabanı Ayarı

Uygulama varsayılan olarak proje kökündeki `veritabani.db` SQLite dosyasını kullanır.
Farklı bir dosya kullanmak isterseniz ortam değişkeni verebilirsiniz:

```bash
export FITNESS_DB_DOSYASI=/tam/yol/fitness.db
```

## Notlar

- Uygulama, veritabanına yazma hatası olsa bile `data/fitness_verisi.json` üzerinden çalışmaya devam eder.
- JSON dosyası her kayıt işleminde otomatik güncellenir.
