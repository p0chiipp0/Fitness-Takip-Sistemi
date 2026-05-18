"""
Fitness Takip Sistemi - gui.py
================================
Tkinter grafik arayüzü — sol sidebar + temiz grid düzeni.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from core.sistemi import FitnessTakipSistemi, Antrenman
from database.veritabani import (
    antrenman_ekle_db,
    sistem_db_senkronize,
    sporcu_ekle_db,
    sporcu_sil_db,
)
# ──────────────────────────────────────────────────────────────
#  TEMA
# ──────────────────────────────────────────────────────────────
C = {
    "bg"        : "#F0F4F8",
    "sidebar"   : "#1E2A3A",
    "sidebar_s" : "#2E4057",
    "card"      : "#FFFFFF",
    "border"    : "#D1D9E0",
    "primary"   : "#2563EB",
    "danger"    : "#EF4444",
    "success"   : "#10B981",
    "warning"   : "#F59E0B",
    "purple"    : "#8B5CF6",
    "text"      : "#1E293B",
    "text_soft" : "#64748B",
    "text_inv"  : "#28ABBC",
    "input_bg"  : "#F8FAFC",
    "header"    : "#1E2A3A",
    "ref_alt"   : "#F8FAFC",
}

F = {
    "title"    : ("Segoe UI", 16, "bold"),
    "subtitle" : ("Segoe UI", 11, "bold"),
    "body"     : ("Segoe UI", 10),
    "small"    : ("Segoe UI", 9),
    "label"    : ("Segoe UI", 9, "bold"),
    "mono"     : ("Consolas", 9),
    "nav"      : ("Segoe UI", 10, "bold"),
    "stat"     : ("Segoe UI", 22, "bold"),
}

PAD = 14


def kart(parent, **kw):
    return tk.Frame(parent, bg=C["card"],
                    highlightbackground=C["border"],
                    highlightthickness=1, **kw)


def etiket(parent, text, stil="body", fg=None, **kw):
    return tk.Label(parent, text=text,
                    bg=parent["bg"], fg=fg or C["text"],
                    font=F[stil], **kw)


def form_satiri(parent, lbl_text, var, row, hint=""):
    """Etiket + Entry + isteğe bağlı ipucu — grid layout."""
    tk.Label(parent, text=lbl_text,
             bg=C["card"], fg=C["text_soft"],
             font=F["label"], anchor="w").grid(
        row=row, column=0, sticky="w",
        padx=(PAD, 8), pady=(10, 2))
    e = tk.Entry(parent, textvariable=var,
                 bg=C["input_bg"], fg=C["text"],
                 insertbackground=C["text"],
                 relief="solid", bd=1,
                 font=F["body"], width=28)
    e.grid(row=row + 1, column=0, sticky="ew",
           padx=(PAD, PAD), pady=(0, 2))
    if hint:
        tk.Label(parent, text=hint,
                 bg=C["card"], fg=C["text_soft"],
                 font=F["small"]).grid(
            row=row + 2, column=0, sticky="w",
            padx=(PAD, 8), pady=(0, 4))
    return e


def buton(parent, text, cmd, color=None, fg="white", **kw):
    color = color or C["primary"]
    return tk.Button(parent, text=text, command=cmd,
                     bg=color, fg=fg,
                     activebackground=color,
                     activeforeground=fg,
                     relief="flat", cursor="hand2",
                     font=F["body"], padx=14, pady=7,
                     bd=0, **kw)


# ──────────────────────────────────────────────────────────────
#  ANA UYGULAMA
# ──────────────────────────────────────────────────────────────
class FitnessApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.sistem = FitnessTakipSistemi()
        self.sistem.yukle()
        sistem_db_senkronize(self.sistem)

        self.title("Fitness Takip Sistemi")
        self.geometry("1180x720")
        self.minsize(900, 600)
        self.configure(bg=C["bg"])
        self.protocol("WM_DELETE_WINDOW", self._kapat)

        self._ttk_stil()
        self._yap()

    def _ttk_stil(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview",
                    background=C["card"], foreground=C["text"],
                    fieldbackground=C["card"], rowheight=30,
                    borderwidth=0, font=F["body"])
        s.configure("Treeview.Heading",
                    background=C["bg"], foreground=C["text_soft"],
                    font=F["label"], relief="flat")
        s.map("Treeview",
              background=[("selected", C["primary"])],
              foreground=[("selected", "white")])
        s.configure("TScrollbar",
                    background=C["border"], troughcolor=C["bg"],
                    borderwidth=0, arrowsize=12)
        s.configure("TCombobox",
                    fieldbackground=C["input_bg"],
                    background=C["input_bg"],
                    foreground=C["text"],
                    selectbackground=C["primary"],
                    font=F["body"])

    def _yap(self):
        # ── Üst başlık ──
        header = tk.Frame(self, bg=C["header"], height=52)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="💪  Fitness Takip Sistemi",
                 bg=C["header"], fg=C["text_inv"],
                 font=F["title"]).pack(side="left", padx=20, pady=12)
        tk.Label(header,
                 text=f"📅  {date.today().strftime('%d %B %Y')}",
                 bg=C["header"], fg="#94A3B8",
                 font=F["small"]).pack(side="right", padx=20)

        # ── İçerik (sidebar + sayfa) ──
        ana = tk.Frame(self, bg=C["bg"])
        ana.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(ana, bg=C["sidebar"], width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._sidebar_yap()

        self.icerik = tk.Frame(ana, bg=C["bg"])
        self.icerik.pack(side="right", fill="both", expand=True)

        self._sayfalar = {
            "sporcular" : SporcuSayfasi(self.icerik, self.sistem, self),
            "antrenman" : AntrenmanSayfasi(self.icerik, self.sistem, self),
            "raporlar"  : RaporSayfasi(self.icerik, self.sistem),
        }
        self._aktif = None
        self.sayfa_goster("sporcular")

    def _sidebar_yap(self):
        tk.Label(self.sidebar, text="MENÜ",
                 bg=C["sidebar"], fg="#475569",
                 font=("Segoe UI", 8, "bold")).pack(
            anchor="w", padx=18, pady=(22, 6))

        self._nav = {}
        for key, lbl in [
            ("sporcular", "👤   Sporcular"),
            ("antrenman", "🏋️   Antrenman Ekle"),
            ("raporlar",  "📊   Raporlar"),
        ]:
            b = tk.Button(self.sidebar, text=lbl,
                          bg=C["sidebar"], fg=C["text_inv"],
                          activebackground=C["sidebar_s"],
                          activeforeground=C["text_inv"],
                          relief="flat", anchor="w",
                          font=F["nav"], padx=18, pady=12,
                          cursor="hand2",
                          command=lambda k=key: self.sayfa_goster(k))
            b.pack(fill="x")
            self._nav[key] = b

        tk.Label(self.sidebar, text="v2.1  •  JSON + SQLite",
                 bg=C["sidebar"], fg="#475569",
                 font=("Segoe UI", 8)).pack(side="bottom", pady=14)

    def sayfa_goster(self, key):
        if self._aktif:
            self._sayfalar[self._aktif].pack_forget()
            self._nav[self._aktif].config(bg=C["sidebar"])
        self._sayfalar[key].pack(fill="both", expand=True)
        self._nav[key].config(bg=C["sidebar_s"])
        self._aktif = key

    def tablo_yenile(self):
        self.sistem.kaydet()
        self._sayfalar["sporcular"].doldur()
        self._sayfalar["raporlar"].guncelle()
        self._sayfalar["antrenman"].guncelle()

    def _kapat(self):
        self.sistem.kaydet()
        self.destroy()


# ──────────────────────────────────────────────────────────────
#  SAYFA 1 — SPORCULAR
# ──────────────────────────────────────────────────────────────
class SporcuSayfasi(tk.Frame):
    def __init__(self, parent, sistem, app):
        super().__init__(parent, bg=C["bg"])
        self.sistem = sistem
        self.app    = app
        self._yap()
        self.doldur()

    def _yap(self):
        tk.Frame(self, bg=C["bg"]).pack(fill="x", padx=20, pady=(18, 0))
        etiket(self, "Sporcu Yönetimi", "title").pack(
            anchor="w", padx=20, pady=(18, 10))

        govde = tk.Frame(self, bg=C["bg"])
        govde.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        govde.columnconfigure(1, weight=1)
        govde.rowconfigure(0, weight=1)

        # ── Form kartı ────────────────────────────────────
        fk = kart(govde, width=280)
        fk.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        fk.grid_propagate(False)
        fk.columnconfigure(0, weight=1)

        etiket(fk, "Yeni Sporcu Ekle", "subtitle").grid(
            row=0, column=0, sticky="w", padx=PAD, pady=(PAD, 4))
        tk.Frame(fk, bg=C["border"], height=1).grid(
            row=1, column=0, sticky="ew", padx=PAD, pady=4)

        self.ad_v   = tk.StringVar()
        self.kilo_v = tk.StringVar()
        self.boy_v  = tk.StringVar()

        form_satiri(fk, "Ad Soyad",  self.ad_v,   2, hint="Örn: Ali Yılmaz")
        form_satiri(fk, "Kilo (kg)", self.kilo_v,  5, hint="Örn: 75.5")
        form_satiri(fk, "Boy (cm)",  self.boy_v,   8, hint="Örn: 178")

        buton(fk, "➕  Sporcu Ekle", self._ekle).grid(
            row=11, column=0, sticky="ew", padx=PAD, pady=(12, 4))
        buton(fk, "🗑  Seçili Sporcuyu Sil", self._sil,
              color=C["danger"]).grid(
            row=12, column=0, sticky="ew", padx=PAD, pady=(0, PAD))

        self.durum = tk.Label(fk, text="", bg=C["card"],
                              fg=C["success"], font=F["small"],
                              wraplength=240, justify="left")
        self.durum.grid(row=13, column=0, sticky="w",
                        padx=PAD, pady=(0, PAD))

        # BMI kutusu
        bmi = tk.Frame(fk, bg=C["ref_alt"],
                       highlightbackground=C["border"],
                       highlightthickness=1)
        bmi.grid(row=14, column=0, sticky="ew",
                 padx=PAD, pady=(4, PAD))
        tk.Label(bmi, text="BMI Kategorileri",
                 bg=C["ref_alt"], fg=C["text_soft"],
                 font=F["label"]).pack(anchor="w", padx=10, pady=(8, 4))
        for aralik, kat, renk in [
            ("< 18.5",    "Zayıf",        C["primary"]),
            ("18.5–24.9", "Normal",        C["success"]),
            ("25–29.9",   "Fazla Kilolu",  C["warning"]),
            ("≥ 30",      "Obez",          C["danger"]),
        ]:
            row_f = tk.Frame(bmi, bg=C["ref_alt"])
            row_f.pack(fill="x", padx=10, pady=1)
            tk.Label(row_f, text=aralik, width=10, anchor="w",
                     bg=C["ref_alt"], fg=renk,
                     font=F["mono"]).pack(side="left")
            tk.Label(row_f, text=kat,
                     bg=C["ref_alt"], fg=C["text_soft"],
                     font=F["small"]).pack(side="left")
        tk.Frame(bmi, height=6, bg=C["ref_alt"]).pack()

        # ── Tablo kartı ───────────────────────────────────
        tk_kart = kart(govde)
        tk_kart.grid(row=0, column=1, sticky="nsew")
        tk_kart.rowconfigure(1, weight=1)
        tk_kart.columnconfigure(0, weight=1)

        etiket(tk_kart, "Kayıtlı Sporcular", "subtitle").grid(
            row=0, column=0, sticky="w", padx=PAD, pady=(PAD, 8))

        sutunlar = ("ID", "Ad Soyad", "Kilo", "Boy",
                    "BMI", "Kayıt", "Toplam Kalori")
        self.tablo = ttk.Treeview(tk_kart, columns=sutunlar,
                                  show="headings")
        for s, g, anc in zip(
            sutunlar,
            [45, 180, 80, 80, 70, 65, 130],
            ["center", "w", "center", "center",
             "center", "center", "center"],
        ):
            self.tablo.heading(s, text=s)
            self.tablo.column(s, width=g, anchor=anc, minwidth=g)

        sb = ttk.Scrollbar(tk_kart, orient="vertical",
                           command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=sb.set)
        self.tablo.grid(row=1, column=0, sticky="nsew",
                        padx=(PAD, 0), pady=(0, PAD))
        sb.grid(row=1, column=1, sticky="ns",
                pady=(0, PAD), padx=(0, 6))

    def doldur(self):
        for r in self.tablo.get_children():
            self.tablo.delete(r)
        for s in self.sistem.tum_sporcular():
            o = s.ozet()
            self.tablo.insert("", "end", values=(
                o["ID"], o["Ad"],
                f"{o['Kilo (kg)']} kg", f"{o['Boy (cm)']} cm",
                o["BMI"], o["Kayıt Sayısı"],
                f"{o['Toplam Kalori']} kcal",
            ))

    def _ekle(self):
        ad = self.ad_v.get().strip()
        if not ad:
            messagebox.showwarning("Eksik Alan", "Ad Soyad boş bırakılamaz.")
            return
        try:
            kilo = float(self.kilo_v.get())
            boy  = float(self.boy_v.get())
        except ValueError:
            messagebox.showwarning("Hata", "Kilo ve Boy sayısal olmalıdır.")
            return
        if kilo <= 0 or boy <= 0:
            messagebox.showwarning("Hata", "Kilo ve Boy 0'dan büyük olmalıdır.")
            return

        db_ok = sporcu_ekle_db(ad, kilo, boy)

        s = self.sistem.sporcu_ekle(ad, kilo, boy) # Mevcut JSON kaydı devam eder
        self.ad_v.set(""); self.kilo_v.set(""); self.boy_v.set("")
        mesaj = (
            f"✅ '{s.ad}' eklendi ve veritabanına kaydedildi."
            if db_ok
            else f"⚠ '{s.ad}' yerel kayda eklendi; veritabanına yazılamadı."
        )
        self.durum.config(
            text=mesaj,
            fg=C["success"] if db_ok else C["warning"])
        self.app.tablo_yenile()

    def _sil(self):
        secili = self.tablo.selection()
        if not secili:
            messagebox.showwarning("Seçim Yok", "Listeden bir sporcu seçin.")
            return
        
        vals = self.tablo.item(secili[0], "values")
        sid, sad = int(vals[0]), vals[1]
        
        if messagebox.askyesno("Onayla", f"'{sad}' kalıcı olarak silinsin mi?"):
            db_ok = sporcu_sil_db(sad)
            
            self.sistem.sporcu_sil(sid) # Yerel sistemden (JSON) siler
            mesaj = (
                f"🗑  '{sad}' silindi."
                if db_ok
                else f"⚠ '{sad}' yerel kayıttan silindi; veritabanı güncellenemedi."
            )
            self.durum.config(text=mesaj, fg=C["danger"] if db_ok else C["warning"])
            self.app.tablo_yenile()

# ──────────────────────────────────────────────────────────────
#  SAYFA 2 — ANTRENMAN TAKVİMİ
# ──────────────────────────────────────────────────────────────
import calendar as cal_mod

# Antrenman türü → renk eşlemesi (takvim hücreleri için)
TUR_RENK = {
    "Koşu"     : "#2563EB",
    "Yüzme"    : "#0EA5E9",
    "Bisiklet" : "#8B5CF6",
    "Ağırlık"  : "#EF4444",
    "Pilates"  : "#10B981",
    "Yoga"     : "#059669",
    "HIIT"     : "#F59E0B",
    "Yürüyüş"  : "#64748B",
}

class AntrenmanSayfasi(tk.Frame):
    def __init__(self, parent, sistem, app):
        super().__init__(parent, bg=C["bg"])
        self.sistem = sistem
        self.app    = app

        bugun = date.today()
        self._yil  = bugun.year
        self._ay   = bugun.month
        self._secili_sporcu = None   # Sporcu nesnesi
        self._secili_gun    = None   # int (gün numarası)

        self._yap()
        self._sporcu_listesi_doldur(ilk_secim=True)

    # ────────── Ana düzen ──────────────────────────────────────
    def _yap(self):
        # Başlık + sporcu seçici barı
        ust = tk.Frame(self, bg=C["bg"])
        ust.pack(fill="x", padx=20, pady=(16, 8))

        etiket(ust, "🗓  Antrenman Takvimi", "title").pack(side="left")

        # Sporcu değiştir butonu (sağ taraf)
        sporcu_cerceve = tk.Frame(ust, bg=C["bg"])
        sporcu_cerceve.pack(side="right")
        tk.Label(sporcu_cerceve, text="Sporcu:", bg=C["bg"],
                 fg=C["text_soft"], font=F["label"]).pack(side="left", padx=(0, 6))
        self.sporcu_var = tk.StringVar()
        self.sporcu_cb  = ttk.Combobox(sporcu_cerceve,
                                        textvariable=self.sporcu_var,
                                        state="readonly", width=28,
                                        font=F["body"])
        self.sporcu_cb.pack(side="left")
        self.sporcu_cb.bind("<<ComboboxSelected>>", lambda _: self._sporcu_degistir())

        # Ana içerik: takvim (sol) + form paneli (sağ)
        govde = tk.Frame(self, bg=C["bg"])
        govde.pack(fill="both", expand=True, padx=20, pady=(0, 14))
        govde.columnconfigure(0, weight=1)
        govde.columnconfigure(1, weight=0)
        govde.rowconfigure(0, weight=1)

        # ── Takvim kartı ───────────────────────────────────────
        self.takvim_kart = kart(govde)
        self.takvim_kart.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self.takvim_kart.columnconfigure(0, weight=1)
        self.takvim_kart.rowconfigure(1, weight=1)

        # Ay navigasyon başlığı
        nav = tk.Frame(self.takvim_kart, bg=C["card"])
        nav.grid(row=0, column=0, sticky="ew", padx=PAD, pady=(PAD, 6))
        buton(nav, "◀", self._onceki_ay,
              color=C["sidebar"], fg=C["text_inv"]
              ).pack(side="left")
        self.ay_lbl = tk.Label(nav, text="", bg=C["card"],
                               fg=C["text"], font=F["subtitle"])
        self.ay_lbl.pack(side="left", expand=True)
        buton(nav, "▶", self._sonraki_ay,
              color=C["sidebar"], fg=C["text_inv"]
              ).pack(side="right")

        # Takvim hücre alanı
        self.grid_cerceve = tk.Frame(self.takvim_kart, bg=C["card"])
        self.grid_cerceve.grid(row=1, column=0, sticky="nsew",
                                padx=PAD, pady=(0, PAD))
        for c in range(7):
            self.grid_cerceve.columnconfigure(c, weight=1, uniform="gun")

        # ── Sağ panel: kaydırılabilir alan ────────────────────
        sag_cerceve = tk.Frame(govde, bg=C["bg"])
        sag_cerceve.grid(row=0, column=1, sticky="nsew")

        sag_canvas = tk.Canvas(sag_cerceve, bg=C["bg"],
                                highlightthickness=0, width=306)
        sag_sb = ttk.Scrollbar(sag_cerceve, orient="vertical",
                                command=sag_canvas.yview)
        sag_canvas.configure(yscrollcommand=sag_sb.set)
        sag_sb.pack(side="right", fill="y")
        sag_canvas.pack(side="left", fill="both", expand=True)

        sag = tk.Frame(sag_canvas, bg=C["bg"])
        sag_win = sag_canvas.create_window((0, 0), window=sag, anchor="nw")

        def _on_configure(e):
            sag_canvas.configure(scrollregion=sag_canvas.bbox("all"))
        def _on_canvas_resize(e):
            sag_canvas.itemconfig(sag_win, width=e.width)
        sag.bind("<Configure>", _on_configure)
        sag_canvas.bind("<Configure>", _on_canvas_resize)

        sag.columnconfigure(0, weight=1)

        # Form kartı
        self.form_kart = kart(sag, width=290)
        self.form_kart.grid(row=0, column=0, sticky="ew")
        self.form_kart.columnconfigure(0, weight=1)

        etiket(self.form_kart, "Antrenman Ekle", "subtitle").grid(
            row=0, column=0, sticky="w", padx=PAD, pady=(PAD, 4))
        tk.Frame(self.form_kart, bg=C["border"], height=1).grid(
            row=1, column=0, sticky="ew", padx=PAD, pady=4)

        # Seçili tarih göstergesi
        self.tarih_lbl = tk.Label(self.form_kart,
                                   text="📅 Takvimden bir gün seçin",
                                   bg=C["card"], fg=C["text_soft"],
                                   font=F["small"], wraplength=240)
        self.tarih_lbl.grid(row=2, column=0, sticky="w",
                             padx=PAD, pady=(6, 2))

        # Antrenman türü
        tk.Label(self.form_kart, text="Antrenman Türü",
                 bg=C["card"], fg=C["text_soft"],
                 font=F["label"], anchor="w").grid(
            row=3, column=0, sticky="w", padx=(PAD, 8), pady=(10, 2))
        self.tur_var = tk.StringVar(value="Koşu")
        self.tur_cb  = ttk.Combobox(self.form_kart,
                                     textvariable=self.tur_var,
                                     values=list(Antrenman.TURLER.keys()),
                                     state="readonly", width=28,
                                     font=F["body"])
        self.tur_cb.grid(row=4, column=0, sticky="ew", padx=PAD, pady=(0, 2))
        self.kat_lbl = tk.Label(self.form_kart, text="",
                                 bg=C["card"], fg=C["primary"],
                                 font=F["small"])
        self.kat_lbl.grid(row=5, column=0, sticky="w", padx=PAD, pady=(0, 4))
        self.tur_var.trace_add("write", lambda *_: self._kat_guncelle())
        self._kat_guncelle()

        # Süre / Kalori
        self.sure_v   = tk.StringVar()
        self.kalori_v = tk.StringVar()
        form_satiri(self.form_kart, "Süre (dakika)", self.sure_v,   6,
                    hint="Örn: 45")
        form_satiri(self.form_kart, "Kalori (kcal)", self.kalori_v, 9,
                    hint="Örn: 350")

        buton(self.form_kart, "✅  Antrenman Kaydet",
              self._kaydet, color=C["success"]).grid(
            row=12, column=0, sticky="ew", padx=PAD, pady=(14, 4))

        self.mesaj = tk.Label(self.form_kart, text="", bg=C["card"],
                              fg=C["success"], font=F["small"],
                              wraplength=255, justify="left")
        self.mesaj.grid(row=13, column=0, sticky="w",
                        padx=PAD, pady=(0, PAD))

        # Efsane kartı
        efsane = kart(sag)
        efsane.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        etiket(efsane, "Antrenman Türleri", "subtitle").pack(
            anchor="w", padx=PAD, pady=(PAD, 4))
        tk.Frame(efsane, bg=C["border"], height=1).pack(
            fill="x", padx=PAD, pady=2)
        for tur, renk in TUR_RENK.items():
            sat = tk.Frame(efsane, bg=C["card"])
            sat.pack(fill="x", padx=PAD, pady=2)
            tk.Frame(sat, bg=renk, width=12, height=12).pack(
                side="left", padx=(0, 8))
            tk.Label(sat, text=tur, bg=C["card"],
                     fg=C["text"], font=F["small"]).pack(side="left")
            kat = Antrenman.TURLER[tur]
            tk.Label(sat, text=f"  {kat}", bg=C["card"],
                     fg=C["text_soft"], font=F["small"]).pack(side="left")
        tk.Frame(efsane, height=8, bg=C["card"]).pack()

        # İlk takvimi çiz
        self._takvim_ciz()

    # ────────── Sporcu listesi ──────────────────────────────────
    def _sporcu_listesi_doldur(self, ilk_secim=False):
        sporcular = self.sistem.tum_sporcular()
        vals = [f"{s.sporcu_id}  –  {s.ad}" for s in sporcular]
        self.sporcu_cb["values"] = vals
        if vals:
            # Mevcut seçimi koru; sadece ilk açılışta veya liste dışına çıkınca ilk sporcuya git
            mevcut = self.sporcu_var.get()
            if ilk_secim or mevcut not in vals:
                self.sporcu_cb.set(vals[0])
                self._sporcu_degistir()

    def _sporcu_degistir(self):
        secim = self.sporcu_var.get()
        if not secim:
            return
        try:
            sid = int(secim.split("–")[0].strip())
        except ValueError:
            return
        self._secili_sporcu = self.sistem.sporcu_bul(sid)
        self._secili_gun    = None
        self._tarih_lbl_temizle()
        self._takvim_ciz()

    def _tarih_lbl_temizle(self):
        self.tarih_lbl.config(text="📅 Takvimden bir gün seçin",
                               fg=C["text_soft"])

    # ────────── Ay navigasyonu ──────────────────────────────────
    def _onceki_ay(self):
        if self._ay == 1:
            self._ay  = 12
            self._yil -= 1
        else:
            self._ay -= 1
        self._secili_gun = None
        self._tarih_lbl_temizle()
        self._takvim_ciz()

    def _sonraki_ay(self):
        if self._ay == 12:
            self._ay  = 1
            self._yil += 1
        else:
            self._ay += 1
        self._secili_gun = None
        self._tarih_lbl_temizle()
        self._takvim_ciz()

    # ────────── Takvim çizimi ───────────────────────────────────
    def _takvim_ciz(self):
        # Eski widget'ları temizle
        for w in self.grid_cerceve.winfo_children():
            w.destroy()

        ay_adlari = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
                     "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
        self.ay_lbl.config(text=f"{ay_adlari[self._ay]}  {self._yil}")

        # Gün başlıkları
        gun_adlari = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
        for col, g in enumerate(gun_adlari):
            renk = C["danger"] if g == "Paz" else C["text_soft"]
            tk.Label(self.grid_cerceve, text=g,
                     bg=C["card"], fg=renk,
                     font=F["label"]).grid(
                row=0, column=col, sticky="ew", pady=(4, 6))

        # Sporcu kayıtlarını bu aya göre filtrele → {gün: [Takip, ...]}
        kayit_haritasi: dict = {}
        if self._secili_sporcu:
            for k in self._secili_sporcu.kayitlar:
                if k.tarih.year == self._yil and k.tarih.month == self._ay:
                    kayit_haritasi.setdefault(k.tarih.day, []).append(k)

        bugun = date.today()

        # cal_mod.monthcalendar → her satır 7 eleman, 0 = boş
        haftalar = cal_mod.monthcalendar(self._yil, self._ay)
        for r, hafta in enumerate(haftalar, start=1):
            self.grid_cerceve.rowconfigure(r, weight=1, minsize=68)
            for col, gun in enumerate(hafta):
                if gun == 0:
                    tk.Frame(self.grid_cerceve, bg=C["card"],
                             highlightbackground=C["border"],
                             highlightthickness=1).grid(
                        row=r, column=col, sticky="nsew",
                        padx=2, pady=2)
                    continue

                # Arka plan rengi
                is_bugun    = (gun == bugun.day and
                               self._yil == bugun.year and
                               self._ay  == bugun.month)
                is_secili   = (gun == self._secili_gun)
                kayitlar_gunde = kayit_haritasi.get(gun, [])

                if is_secili:
                    hucre_bg = "#DBEAFE"        # açık mavi seçili
                elif is_bugun:
                    hucre_bg = "#EFF6FF"        # çok açık mavi bugün
                else:
                    hucre_bg = C["card"]

                cerceve = tk.Frame(self.grid_cerceve,
                                   bg=hucre_bg,
                                   highlightbackground=C["primary"] if is_secili else C["border"],
                                   highlightthickness=2 if is_secili else 1,
                                   cursor="hand2")
                cerceve.grid(row=r, column=col, sticky="nsew",
                             padx=2, pady=2)
                cerceve.columnconfigure(0, weight=1)

                # Gün numarası
                fg_gun = C["danger"] if col == 6 else (C["primary"] if is_bugun else C["text"])
                num_lbl = tk.Label(cerceve, text=str(gun),
                                   bg=hucre_bg, fg=fg_gun,
                                   font=("Segoe UI", 9, "bold"))
                num_lbl.grid(row=0, column=0, sticky="nw", padx=5, pady=(4, 1))

                # Antrenman etiketleri (en fazla 3, sonrası "...")
                for idx, kayit in enumerate(kayitlar_gunde[:3]):
                    renk_bg = TUR_RENK.get(kayit.antrenman.tur, C["primary"])
                    etiket_f = tk.Frame(cerceve, bg=renk_bg,
                                        highlightthickness=0)
                    etiket_f.grid(row=idx + 1, column=0,
                                  sticky="ew", padx=4, pady=1)
                    kisa = kayit.antrenman.tur[:7]
                    tk.Label(etiket_f, text=kisa,
                             bg=renk_bg, fg="white",
                             font=("Segoe UI", 7, "bold"),
                             padx=3, pady=1).pack(fill="x")

                if len(kayitlar_gunde) > 3:
                    tk.Label(cerceve, text=f"+{len(kayitlar_gunde)-3} daha",
                             bg=hucre_bg, fg=C["text_soft"],
                             font=("Segoe UI", 7)).grid(
                        row=4, column=0, sticky="w", padx=5)

                # Tıklama bağlama
                _gun = gun
                for widget in [cerceve, num_lbl]:
                    widget.bind("<Button-1>",
                                lambda e, g=_gun: self._gun_sec(g))

    # ────────── Gün seçimi ──────────────────────────────────────
    def _gun_sec(self, gun: int):
        self._secili_gun = gun
        secili_tarih = date(self._yil, self._ay, gun)
        if self._secili_sporcu:
            ad = self._secili_sporcu.ad
        else:
            ad = "Sporcu seçilmedi"
        self.tarih_lbl.config(
            text=f"📅  {secili_tarih.strftime('%d %B %Y')}  —  {ad}",
            fg=C["primary"])
        self._takvim_ciz()

    # ────────── Yardımcı metodlar ───────────────────────────────
    def _kat_guncelle(self):
        kat = Antrenman.TURLER.get(self.tur_var.get(), "")
        self.kat_lbl.config(text=f"Kategori: {kat}")

    def guncelle(self):
        """Dışarıdan çağrılabilir yenileme (sporcu eklenince vs.)"""
        self._sporcu_listesi_doldur(ilk_secim=False)
        self._takvim_ciz()

    # ────────── Kaydetme ────────────────────────────────────────
    def _kaydet(self):
        if not self._secili_sporcu:
            messagebox.showwarning("Sporcu Seçilmedi",
                                   "Lütfen üstten bir sporcu seçin.")
            return
        if not self._secili_gun:
            messagebox.showwarning("Tarih Seçilmedi",
                                   "Lütfen takvimden bir gün seçin.")
            return
        try:
            tur    = self.tur_var.get()
            sure   = float(self.sure_v.get())
            kalori = float(self.kalori_v.get())
        except ValueError:
            messagebox.showwarning("Hata",
                                   "Süre ve Kalori sayısal olmalıdır.")
            return
        if sure <= 0:
            messagebox.showwarning("Hata", "Süre 0'dan büyük olmalıdır.")
            return
        if kalori < 0:
            messagebox.showwarning("Hata", "Kalori negatif olamaz.")
            return

        secili_tarih = date(self._yil, self._ay, self._secili_gun)

        db_ok = antrenman_ekle_db(
            self._secili_sporcu.ad, tur, sure, kalori, tarih=secili_tarih
        )

        # Yerel sisteme kaydet
        a = self.sistem.antrenman_olustur(tur, sure)
        self._secili_sporcu.ilerleme_kaydet(a, kalori, tarih=secili_tarih)

        self.sure_v.set("")
        self.kalori_v.set("")
        ek = "veritabanına kaydedildi" if db_ok else "yerel kayda eklendi"
        self.mesaj.config(
            text=f"✅ {self._secili_sporcu.ad}\n"
                 f"{secili_tarih.strftime('%d.%m.%Y')} → {tur} {ek}.",
            fg=C["success"] if db_ok else C["warning"])

        self.app.tablo_yenile()
        self._takvim_ciz()   # takvimi anlık güncelle

# ──────────────────────────────────────────────────────────────
#  SAYFA 3 — RAPORLAR
# ──────────────────────────────────────────────────────────────
import tkinter.font as tkfont

class RaporSayfasi(tk.Frame):
    def __init__(self, parent, sistem):
        super().__init__(parent, bg=C["bg"])
        self.sistem = sistem
        self._secili_sporcu = None
        self._yap()
        self.guncelle()

    # ────────── Ana iskelet ─────────────────────────────────────
    def _yap(self):
        # ── Başlık + üst stat kartları ──
        ust = tk.Frame(self, bg=C["bg"])
        ust.pack(fill="x", padx=20, pady=(16, 10))
        etiket(ust, "📊  Raporlar & İstatistikler", "title").pack(anchor="w")

        self.kart_satiri = tk.Frame(self, bg=C["bg"])
        self.kart_satiri.pack(fill="x", padx=20, pady=(0, 12))

        # ── Alt: sol panel (sporcu listesi) + sağ panel (detay) ──
        alt = tk.Frame(self, bg=C["bg"])
        alt.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        alt.columnconfigure(1, weight=1)
        alt.rowconfigure(0, weight=1)

        # ── Sol: Sporcu Listesi ──
        sol = kart(alt, width=230)
        sol.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        sol.grid_propagate(False)
        sol.columnconfigure(0, weight=1)
        sol.rowconfigure(1, weight=1)

        etiket(sol, "Sporcular", "subtitle").grid(
            row=0, column=0, sticky="w", padx=PAD, pady=(PAD, 6))

        self.sporcu_lb = tk.Listbox(
            sol, font=F["body"],
            bg=C["card"], fg=C["text"],
            selectbackground=C["primary"],
            selectforeground="white",
            activestyle="none",
            relief="flat", bd=0,
            highlightthickness=0,
            cursor="hand2",
        )
        self.sporcu_lb.grid(row=1, column=0, sticky="nsew",
                             padx=(6, 0), pady=(0, PAD))
        sb_sol = ttk.Scrollbar(sol, orient="vertical",
                                command=self.sporcu_lb.yview)
        sb_sol.grid(row=1, column=1, sticky="ns", pady=(0, PAD), padx=(0, 4))
        self.sporcu_lb.configure(yscrollcommand=sb_sol.set)
        self.sporcu_lb.bind("<<ListboxSelect>>", self._sporcu_sec)

        # ── Sağ: Detay paneli (scroll'lu) ──
        sag_wrap = tk.Frame(alt, bg=C["bg"])
        sag_wrap.grid(row=0, column=1, sticky="nsew")
        sag_wrap.columnconfigure(0, weight=1)
        sag_wrap.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(sag_wrap, bg=C["bg"],
                                 highlightthickness=0)
        sb_sag = ttk.Scrollbar(sag_wrap, orient="vertical",
                                command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb_sag.set)
        sb_sag.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.detay = tk.Frame(self.canvas, bg=C["bg"])
        self._win = self.canvas.create_window(
            (0, 0), window=self.detay, anchor="nw")

        def _cfg(e):
            self.canvas.configure(
                scrollregion=self.canvas.bbox("all"))
        def _rsz(e):
            self.canvas.itemconfig(self._win, width=e.width)

        self.detay.bind("<Configure>", _cfg)
        self.canvas.bind("<Configure>", _rsz)
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(
                int(-1 * (e.delta / 120)), "units"))

    # ────────── Üst stat kartları ───────────────────────────────
    def _stat_kart(self, baslik, deger, renk, simge):
        k = kart(self.kart_satiri, padx=20, pady=12)
        k.pack(side="left", padx=(0, 10))
        tk.Label(k, text=simge, bg=C["card"],
                 font=("Segoe UI", 20)).pack(anchor="w")
        tk.Label(k, text=deger, bg=C["card"],
                 fg=renk, font=F["stat"]).pack(anchor="w")
        tk.Label(k, text=baslik, bg=C["card"],
                 fg=C["text_soft"], font=F["small"]).pack(anchor="w")

    # ────────── Sporcu listbox seçimi ───────────────────────────
    def _sporcu_sec(self, event=None):
        sel = self.sporcu_lb.curselection()
        if not sel:
            return
        idx = sel[0]
        sp  = self.sistem.tum_sporcular()
        if idx < len(sp):
            self._secili_sporcu = sp[idx]
            self._detay_ciz()

    # ────────── Detay çizimi ────────────────────────────────────
    def _detay_ciz(self):
        for w in self.detay.winfo_children():
            w.destroy()

        s = self._secili_sporcu
        if s is None:
            tk.Label(self.detay,
                     text="← Soldan bir sporcu seçin",
                     bg=C["bg"], fg=C["text_soft"],
                     font=F["subtitle"]).pack(pady=60)
            return

        # ── 1. Bilgi + BMI kartı ──
        ust = tk.Frame(self.detay, bg=C["bg"])
        ust.pack(fill="x", pady=(0, 12))
        ust.columnconfigure(0, weight=2)
        ust.columnconfigure(1, weight=1)

        # Bilgi kartı
        bk = kart(ust)
        bk.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        bk.columnconfigure(1, weight=1)

        # Avatar dairesi
        av = tk.Canvas(bk, width=58, height=58,
                        bg=C["card"], highlightthickness=0)
        av.grid(row=0, column=0, rowspan=4, padx=(PAD, 10), pady=PAD)
        av.create_oval(4, 4, 54, 54, fill=C["primary"], outline="")
        harf = s.ad[0].upper()
        av.create_text(29, 29, text=harf,
                        fill="white", font=("Segoe UI", 22, "bold"))

        tk.Label(bk, text=s.ad, bg=C["card"],
                 fg=C["text"], font=F["subtitle"]).grid(
            row=0, column=1, sticky="w", pady=(PAD, 0))
        tk.Label(bk, text=f"ID: {s.sporcu_id}",
                 bg=C["card"], fg=C["text_soft"],
                 font=F["small"]).grid(row=1, column=1, sticky="w")

        # Detay bilgileri (kilo/boy/kayıt/kalori)
        bilgi_alani = tk.Frame(bk, bg=C["card"])
        bilgi_alani.grid(row=2, column=0, columnspan=2,
                          sticky="ew", padx=PAD, pady=(6, PAD))
        for col, (lbl, val, renk) in enumerate([
            ("⚖  Kilo",    f"{s.kilo} kg",             C["text"]),
            ("📏 Boy",     f"{s.boy} cm",               C["text"]),
            ("📋 Kayıt",   str(len(s.kayitlar)),        C["primary"]),
            ("🔥 Kalori",  f"{int(s.toplam_kalori())} kcal", C["warning"]),
        ]):
            bilgi_alani.columnconfigure(col, weight=1)
            blok = tk.Frame(bilgi_alani, bg=C["ref_alt"],
                            highlightbackground=C["border"],
                            highlightthickness=1)
            blok.grid(row=0, column=col, sticky="ew", padx=3, pady=2)
            tk.Label(blok, text=lbl, bg=C["ref_alt"],
                     fg=C["text_soft"], font=F["small"]).pack(pady=(6, 0))
            tk.Label(blok, text=val, bg=C["ref_alt"],
                     fg=renk, font=F["label"]).pack(pady=(0, 6))

        # BMI kartı
        bmi_val = s.vucut_kitle_indeksi()
        if bmi_val < 18.5:
            bmi_kat, bmi_renk = "Zayıf",       C["primary"]
        elif bmi_val < 25:
            bmi_kat, bmi_renk = "Normal ✓",    C["success"]
        elif bmi_val < 30:
            bmi_kat, bmi_renk = "Fazla Kilolu", C["warning"]
        else:
            bmi_kat, bmi_renk = "Obez",         C["danger"]

        bmik = kart(ust)
        bmik.grid(row=0, column=1, sticky="nsew")
        tk.Label(bmik, text="Vücut Kitle İndeksi",
                 bg=C["card"], fg=C["text_soft"],
                 font=F["label"]).pack(anchor="w", padx=PAD, pady=(PAD, 2))
        tk.Label(bmik, text=str(bmi_val),
                 bg=C["card"], fg=bmi_renk,
                 font=("Segoe UI", 32, "bold")).pack(anchor="w", padx=PAD)
        tk.Label(bmik, text=bmi_kat,
                 bg=C["card"], fg=bmi_renk,
                 font=F["subtitle"]).pack(anchor="w", padx=PAD)

        # BMI bar
        bar_f = tk.Frame(bmik, bg=C["card"])
        bar_f.pack(fill="x", padx=PAD, pady=(8, 4))
        toplam_px = 180
        clamp = min(max(bmi_val, 10), 40)
        dolu  = int((clamp - 10) / 30 * toplam_px)
        bar_bg = tk.Frame(bar_f, bg=C["border"], height=8,
                           width=toplam_px)
        bar_bg.pack_propagate(False)
        bar_bg.pack(anchor="w")
        tk.Frame(bar_bg, bg=bmi_renk, height=8,
                 width=dolu).place(x=0, y=0)
        tk.Label(bmik,
                 text=f"Hedef: 18.5 – 24.9",
                 bg=C["card"], fg=C["text_soft"],
                 font=F["small"]).pack(anchor="w", padx=PAD, pady=(0, PAD))

        # ── 2. Antrenman dağılımı + haftalık özet ──
        orta = tk.Frame(self.detay, bg=C["bg"])
        orta.pack(fill="x", pady=(0, 12))
        orta.columnconfigure(0, weight=1)
        orta.columnconfigure(1, weight=1)

        # Antrenman türü dağılımı
        dagk = kart(orta)
        dagk.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        etiket(dagk, "Antrenman Dağılımı", "subtitle").pack(
            anchor="w", padx=PAD, pady=(PAD, 4))
        tk.Frame(dagk, bg=C["border"], height=1).pack(
            fill="x", padx=PAD, pady=2)

        tur_say: dict = {}
        for k2 in s.kayitlar:
            tur_say[k2.antrenman.tur] = tur_say.get(k2.antrenman.tur, 0) + 1

        if tur_say:
            toplam_k = len(s.kayitlar)
            for tur, say in sorted(tur_say.items(),
                                    key=lambda x: -x[1]):
                yuzde = int(say / toplam_k * 100)
                renk  = TUR_RENK.get(tur, C["primary"])
                sat   = tk.Frame(dagk, bg=C["card"])
                sat.pack(fill="x", padx=PAD, pady=3)
                sat.columnconfigure(1, weight=1)

                tk.Label(sat, text=tur, bg=C["card"],
                         fg=C["text"], font=F["small"],
                         width=10, anchor="w").grid(
                    row=0, column=0, sticky="w")

                bar_c = tk.Frame(sat, bg=C["border"], height=10)
                bar_c.grid(row=0, column=1, sticky="ew",
                            padx=(6, 6))
                bar_c.update_idletasks()
                tk.Frame(bar_c, bg=renk, height=10).place(
                    relwidth=yuzde / 100, relheight=1)

                tk.Label(sat, text=f"{say}x  {yuzde}%",
                         bg=C["card"], fg=C["text_soft"],
                         font=F["mono"], width=9,
                         anchor="e").grid(row=0, column=2, sticky="e")
        else:
            tk.Label(dagk, text="Henüz kayıt yok",
                     bg=C["card"], fg=C["text_soft"],
                     font=F["small"]).pack(pady=20)
        tk.Frame(dagk, height=8, bg=C["card"]).pack()

        # Son 7 günlük kalori özeti (mini bar chart)
        hftk = kart(orta)
        hftk.grid(row=0, column=1, sticky="nsew")
        etiket(hftk, "Son 7 Günlük Kalori", "subtitle").pack(
            anchor="w", padx=PAD, pady=(PAD, 4))
        tk.Frame(hftk, bg=C["border"], height=1).pack(
            fill="x", padx=PAD, pady=2)

        bugun = date.today()
        gun_kalorileri = {}
        for k2 in s.kayitlar:
            fark = (bugun - k2.tarih).days
            if 0 <= fark <= 6:
                gun_kalorileri[fark] = \
                    gun_kalorileri.get(fark, 0) + k2.kalori

        maks = max(gun_kalorileri.values()) if gun_kalorileri else 1
        bar_alan = tk.Frame(hftk, bg=C["card"])
        bar_alan.pack(fill="x", padx=PAD, pady=(6, PAD))

        gun_adlari = ["Paz", "Cmt", "Cum", "Per",
                      "Çar", "Sal", "Pzt"]
        for g in range(6, -1, -1):
            kal   = gun_kalorileri.get(g, 0)
            tarih = bugun - __import__("datetime").timedelta(days=g)
            gun_adi = gun_adlari[tarih.weekday() if tarih.weekday() < 7 else 0]
            gun_adi = ["Pzt","Sal","Çar","Per","Cum","Cmt","Paz"][tarih.weekday()]

            col_f = tk.Frame(bar_alan, bg=C["card"])
            col_f.pack(side="left", expand=True, fill="x", padx=2)

            yukseklik = max(int(kal / maks * 70), 2) if kal else 2
            bos       = 72 - yukseklik

            tk.Frame(col_f, bg=C["card"], height=bos).pack()
            renk_bar = C["primary"] if kal > 0 else C["border"]
            tk.Frame(col_f, bg=renk_bar,
                     height=yukseklik).pack(fill="x")
            tk.Label(col_f,
                     text=str(int(kal)) if kal else "—",
                     bg=C["card"], fg=C["text_soft"],
                     font=("Segoe UI", 7)).pack()
            tk.Label(col_f, text=gun_adi,
                     bg=C["card"], fg=C["text_soft"],
                     font=("Segoe UI", 7)).pack()

        # ── 3. Tüm antrenman kayıtları tablosu ──
        tab_k = kart(self.detay)
        tab_k.pack(fill="both", expand=True, pady=(0, 8))
        tab_k.columnconfigure(0, weight=1)
        tab_k.rowconfigure(1, weight=1)

        etiket(tab_k, f"Antrenman Geçmişi  ({len(s.kayitlar)} kayıt)",
               "subtitle").grid(row=0, column=0, columnspan=2,
                                 sticky="w", padx=PAD, pady=(PAD, 6))

        sutunlar = ("Tarih", "Antrenman", "Kategori",
                    "Süre (dk)", "Kalori")
        self.kayit_tablo = ttk.Treeview(
            tab_k, columns=sutunlar, show="headings", height=8)
        for s2, g, anc in zip(
            sutunlar,
            [110, 130, 150, 100, 120],
            ["center", "w", "w", "center", "center"],
        ):
            self.kayit_tablo.heading(s2, text=s2)
            self.kayit_tablo.column(s2, width=g,
                                     anchor=anc, minwidth=g)

        tb_sb = ttk.Scrollbar(tab_k, orient="vertical",
                               command=self.kayit_tablo.yview)
        self.kayit_tablo.configure(yscrollcommand=tb_sb.set)
        self.kayit_tablo.grid(row=1, column=0, sticky="nsew",
                               padx=(PAD, 0), pady=(0, PAD))
        tb_sb.grid(row=1, column=1, sticky="ns",
                   pady=(0, PAD), padx=(0, 6))
        self.kayit_tablo.tag_configure("alt", background=C["ref_alt"])

        kayitlar_sirali = sorted(s.kayitlar,
                                  key=lambda k2: k2.tarih, reverse=True)
        for i, kayit in enumerate(kayitlar_sirali):
            o   = kayit.gunluk_ozet()
            tag = "alt" if i % 2 else ""
            self.kayit_tablo.insert("", "end", tags=(tag,), values=(
                o["Tarih"], o["Antrenman"], o["Kategori"],
                f"{o['Süre (dk)']} dk", f"{o['Yakılan Kalori']} kcal",
            ))

        if not s.kayitlar:
            tk.Label(tab_k,
                     text="Bu sporcu için henüz antrenman kaydı bulunmuyor.",
                     bg=C["card"], fg=C["text_soft"],
                     font=F["small"]).grid(
                row=1, column=0, pady=30)

    # ────────── Genel güncelleme ─────────────────────────────────
    def guncelle(self):
        # Üst stat kartları
        for w in self.kart_satiri.winfo_children():
            w.destroy()

        sp        = self.sistem.tum_sporcular()
        top_kayit = sum(len(s.kayitlar) for s in sp)
        top_kal   = sum(s.toplam_kalori() for s in sp)
        aktif     = self.sistem.en_aktif_sporcu()
        aktif_ad  = aktif.ad.split()[0] if aktif else "—"

        self._stat_kart("Toplam Sporcu",   str(len(sp)),
                         C["primary"], "👤")
        self._stat_kart("Toplam Kayıt",    str(top_kayit),
                         C["success"], "📋")
        self._stat_kart("Toplam Kalori",   f"{int(top_kal)} kcal",
                         C["warning"], "🔥")
        self._stat_kart("En Aktif Sporcu", aktif_ad,
                         C["purple"],  "🏆")

        # Sporcu listbox'ı yenile (seçimi koru)
        secili_id = (self._secili_sporcu.sporcu_id
                     if self._secili_sporcu else None)
        self.sporcu_lb.delete(0, "end")
        for i, s in enumerate(sp):
            kayit_str = f"  {s.ad}  ({len(s.kayitlar)} kayıt)"
            self.sporcu_lb.insert("end", kayit_str)
            if s.sporcu_id == secili_id:
                self.sporcu_lb.selection_set(i)
                self.sporcu_lb.see(i)

        # Eğer daha önce seçili sporcu varsa detayı yenile
        if self._secili_sporcu:
            # Güncel nesneyi bul (veri değişmiş olabilir)
            guncels = self.sistem.sporcu_bul(
                self._secili_sporcu.sporcu_id)
            if guncels:
                self._secili_sporcu = guncels
            self._detay_ciz()
        elif sp:
            # İlk açılışta otomatik ilk sporcuyu seç
            self._secili_sporcu = sp[0]
            self.sporcu_lb.selection_set(0)
            self._detay_ciz()


# ──────────────────────────────────────────────────────────────
#  GİRİŞ NOKTASI
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uygulama = FitnessApp()
    uygulama.mainloop()
