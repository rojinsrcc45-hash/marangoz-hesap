import flet as ft
import os
import warnings

# Terminaldeki gereksiz uyarıları kapatır
os.environ["FLET_LOG_LEVEL"] = "error"
warnings.filterwarnings("ignore")

def main(page: ft.Page):
    page.title = "Maliyet Hesaplama"
    page.window_width = 400
    page.window_height = 850
    page.bgcolor = "white" 
    page.scroll = "auto"
    page.padding = 20
    page.debug = False 

    # SADECE BU LİSTEDEKİLER SABİT KALACAK, SİLİNEMEYECEK
    ana_malzemeler = ["Tabaka", "Arkalık", "Menteşe", "Kaşıklık", "Çöp Kutusu", "Çekmece", "Hırdavat", "Nakliye" , "Personel"]

    fiyatlar = {
        "Tabaka": 3500, "Arkalık": 1000, "Menteşe": 60, 
        "Kaşıklık": 300, "Çöp Kutusu": 2000, "Çekmece": 300, 
        "Hırdavat": 1000, "Nakliye": 1000 , "Personel": 2000
    }
    inputs = {}
    price_inputs = {}

    # Sadece Müşteri Fiyatı görünecek (Maliyet gizlendi)
    musteri_baslik = ft.Text("Müşteri Fiyatı:", size=16, color="blue", weight="bold")
    sonuc_text = ft.Text("0.00 TL", size=40, color="dark blue", weight="bold")

    entries_container = ft.Column(spacing=10)
    settings_view = ft.Column(spacing=15, visible=False)

    # --- HESAPLAMA ---
    def hesapla(e):
        toplam = 0
        for urun, fiyat in fiyatlar.items():
            if urun in inputs and inputs[urun].value:
                try: 
                    toplam += float(inputs[urun].value) * fiyat
                except: 
                    pass
        # Sadece x2 yapılmış müşteri fiyatını ekrana basıyoruz
        sonuc_text.value = f"{toplam * 2:,.2f} TL"
        page.update()

    # --- AYARLARI KAYDETME ---
    def fiyat_kaydet(e):
        for urun in fiyatlar:
            try: 
                fiyatlar[urun] = float(price_inputs[urun].value)
            except: 
                pass
        settings_view.visible = False
        main_view.visible = True
        page.update()

    def ayarları_ac(e):
        main_view.visible = False
        settings_view.visible = True
        page.update()

    # --- ARAYÜZÜ YENİLEME VE SİLME İŞLEMİ ---
    def refresh_ui():
        entries_container.controls.clear()
        settings_view.controls.clear()
        
        settings_view.controls.append(ft.Text("Fiyat Ayarları", size=24, weight="bold", color="pink"))
        
        def sil_fonksiyonu_olustur(silinecek_urun):
            def sil(e):
                fiyatlar.pop(silinecek_urun, None)
                inputs.pop(silinecek_urun, None)
                price_inputs.pop(silinecek_urun, None)
                refresh_ui() 
            return sil

        for urun in list(fiyatlar.keys()):
            
            # --- ANA EKRAN DİZİLİMİ ---
            if urun in ana_malzemeler:
                # ANA MALZEME: Tam genişlikte (340) olur, silme butonu EKLENMEZ!
                if urun not in inputs:
                    inputs[urun] = ft.TextField(label=f"{urun} Miktarı", width=340, border_color="yellow", bgcolor="white", color="pink", border_radius=10)
                entries_container.controls.append(inputs[urun])
            else:
                # YENİ EKLENEN MALZEME: Yanına "SİL" yazısı gelir!
                if urun not in inputs:
                    inputs[urun] = ft.TextField(label=f"{urun} Miktarı", width=280, border_color="pink", bgcolor="white", color="pink", border_radius=10)
                
                sil_buton = ft.TextButton("SİL", on_click=sil_fonksiyonu_olustur(urun), style=ft.ButtonStyle(color="red"))
                satir = ft.Row([inputs[urun], sil_buton], alignment="start")
                entries_container.controls.append(satir)
            
            # --- AYARLAR EKRANI DİZİLİMİ ---
            if urun not in price_inputs:
                price_inputs[urun] = ft.TextField(value=str(fiyatlar[urun]), label=f"{urun} Fiyatı", width=340, color="black", border_color="purple")
            else:
                price_inputs[urun].value = str(fiyatlar[urun])
                
            settings_view.controls.append(price_inputs[urun])
            
        settings_view.controls.append(
            ft.FilledButton("KAYDET VE GERİ DÖN", on_click=fiyat_kaydet, width=340, style=ft.ButtonStyle(bgcolor="orange"))
        )
        page.update()

    # --- YENİ ÜRÜN EKLEME ---
    yeni_urun_input = ft.TextField(label="Malzeme Adı", width=200, border_color="pink", color="pink", height=50)
    
    def urun_ekle_iptal(e):
        ekleme_alani.visible = False
        add_btn.visible = True
        yeni_urun_input.value = ""
        page.update()

    def urun_ekle_onay(e):
        yeni_urun = yeni_urun_input.value.strip()
        if yeni_urun and yeni_urun not in fiyatlar:
            fiyatlar[yeni_urun] = 0.0
            yeni_urun_input.value = "" 
            ekleme_alani.visible = False 
            add_btn.visible = True       
            refresh_ui()                 
        else:
            urun_ekle_iptal(e)

    btn_check = ft.TextButton("✔️ EKLE", on_click=urun_ekle_onay, style=ft.ButtonStyle(color="green"))
    btn_close = ft.TextButton("❌", on_click=urun_ekle_iptal, style=ft.ButtonStyle(color="red"))
        
    ekleme_alani = ft.Row([yeni_urun_input, btn_check, btn_close], visible=False, alignment="start")

    def ekleme_alanini_ac(e):
        add_btn.visible = False
        ekleme_alani.visible = True 
        page.update()

    add_btn = ft.Container(
        content=ft.Row([ft.Text("➕", size=20), ft.Text("YENİ ÜRÜN EKLE", color="orange", weight="bold")], alignment="start"),
        on_click=ekleme_alanini_ac,
        padding=ft.padding.only(top=5, bottom=5)
    )

    # --- BAŞLIK VE AYARLAR ÇARKI (HATA VERMEYEN YENİ YÖNTEM) ---
    settings_btn = ft.Container(content=ft.Text("⚙️", size=28), on_click=ayarları_ac, tooltip="Ayarlar")

    header = ft.Container(
        content=ft.Row([
            ft.Container(width=28), # Sağdaki çarkı dengeleyip yazıyı tam ortaya almak için görünmez boşluk
            ft.Text("Maliyet Hesaplama", size=24, weight="bold", color="black", text_align="center", expand=True),
            settings_btn
        ], alignment="spaceBetween"),
        bgcolor="purple", # <--- ARKA PLANA RENK VERDİĞİMİZ YER BURASI!
        padding=10,
        border_radius=10   # Yuvarlak köşeler
    )

    # --- ANA EKRAN DÜZENİ ---
    main_view = ft.Column([
        header,
        ft.Divider(height=10, color="pink"),
        entries_container,
        add_btn,           
        ekleme_alani,      
        ft.Divider(height=10, color="purple"),
        # Maliyet yazısını sildik, sadece müşteri fiyatı var!
        musteri_baslik,
        sonuc_text,
        ft.Divider(height=15, color="transparent"),
        ft.FilledButton("HESAPLA", on_click=hesapla, width=340, height=55, style=ft.ButtonStyle(bgcolor="orange", color="white")),
    ])

    page.add(main_view, settings_view)
    refresh_ui()

if __name__ == "__main__":
    ft.app(target=main)