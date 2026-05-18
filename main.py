"""
Fitness Takip Sistemi
=====================
Giriş noktası — sadece bu dosyayı çalıştırın:

    python main.py

Proje yapısı:
    main.py              ← Burası
    core/sistemi.py      ← İş mantığı (Sporcu, Antrenman, Takip sınıfları)
    database/veritabani.py  ← SQLite bağlantısı
    ui/gui.py            ← Tkinter arayüzü
    data/               ← JSON kayıt dosyaları
"""

import sys
import os

# Alt paketlerin import edilebilmesi için proje kökünü path'e ekle
sys.path.insert(0, os.path.dirname(__file__))

from ui.gui import FitnessApp


def main():
    uygulama = FitnessApp()
    uygulama.mainloop()


if __name__ == "__main__":
    main()
