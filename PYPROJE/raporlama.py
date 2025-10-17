"""
Raporlama Sistemi Modülü

Bu modül sistemdeki veriler için raporlar oluşturur ve
grafik destekli görselleştirmeler sağlar.

Özellikler:
- Metin tabanlı raporlar
- Grafik destekli raporlar (matplotlib, plotly)
- PDF çıktı desteği
- Excel çıktı desteği
- Çeşitli rapor türleri
"""

import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime, date, timedelta
import os
from veritabani import *
import json

class RaporOlusturucu:
    """
    Rapor oluşturma sınıfı - Factory Pattern kullanır
    """
    
    def __init__(self):
        """Rapor oluşturucu başlatır"""
        self.session = SessionLocal()
        self.rapor_dizini = "raporlar"
        self._dizin_olustur()
    
    def _dizin_olustur(self):
        """Rapor dizinini oluşturur"""
        if not os.path.exists(self.rapor_dizini):
            os.makedirs(self.rapor_dizini)
    
    def calisan_raporu(self, departman_id=None):
        """
        Çalışan raporu oluşturur
        """
        try:
            query = self.session.query(Calisan, Departman).join(Departman)
            
            if departman_id:
                query = query.filter(Calisan.departman_id == departman_id)
            
            calisanlar = query.all()
            
            if not calisanlar:
                print("Rapor için veri bulunamadı!")
                return
            
            # Metin raporu
            self._calisan_metin_raporu(calisanlar)
            
            # Grafik raporu
            self._calisan_grafik_raporu(calisanlar)
            
            print("Çalışan raporu başarıyla oluşturuldu!")
            
        except Exception as e:
            print(f"Çalışan raporu oluşturulurken hata: {e}")
    
    def _calisan_metin_raporu(self, calisanlar):
        """Çalışan metin raporu oluşturur"""
        rapor_tarihi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        rapor_icerik = f"""
ÇALIŞAN RAPORU
===============
Rapor Tarihi: {rapor_tarihi}
Toplam Çalışan Sayısı: {len(calisanlar)}

DETAYLI LİSTE
--------------
"""
        
        for calisan, departman in calisanlar:
            rapor_icerik += f"""
Çalışan ID: {calisan.id}
Ad Soyad: {calisan.ad} {calisan.soyad}
TC No: {calisan.tc_no}
Email: {calisan.email}
Telefon: {calisan.telefon}
Departman: {departman.ad}
Pozisyon: {calisan.pozisyon}
Maaş: {calisan.maas:,.2f} TL
İşe Başlama: {calisan.ise_baslama_tarihi}
Aktif: {'Evet' if calisan.aktif else 'Hayır'}
----------------------------------------
"""
        
        # Dosyaya kaydet
        dosya_adi = f"calisan_raporu_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        dosya_yolu = os.path.join(self.rapor_dizini, dosya_adi)
        
        with open(dosya_yolu, 'w', encoding='utf-8') as f:
            f.write(rapor_icerik)
        
        print(f"Metin raporu kaydedildi: {dosya_yolu}")
    
    def _calisan_grafik_raporu(self, calisanlar):
        """Çalışan grafik raporu oluşturur"""
        # Departman bazında çalışan sayıları
        departman_sayilari = {}
        for calisan, departman in calisanlar:
            if departman.ad in departman_sayilari:
                departman_sayilari[departman.ad] += 1
            else:
                departman_sayilari[departman.ad] = 1
        
        # Matplotlib grafik
        plt.figure(figsize=(12, 8))
        
        # Alt grafikler
        plt.subplot(2, 2, 1)
        departmanlar = list(departman_sayilari.keys())
        sayilar = list(departman_sayilari.values())
        
        plt.bar(departmanlar, sayilar, color='skyblue')
        plt.title('Departman Bazında Çalışan Sayıları')
        plt.xlabel('Departmanlar')
        plt.ylabel('Çalışan Sayısı')
        plt.xticks(rotation=45)
        
        # Maaş dağılımı
        plt.subplot(2, 2, 2)
        maaslar = [calisan.maas for calisan, _ in calisanlar if calisan.maas > 0]
        if maaslar:
            plt.hist(maaslar, bins=10, color='lightgreen', alpha=0.7)
            plt.title('Maaş Dağılımı')
            plt.xlabel('Maaş (TL)')
            plt.ylabel('Çalışan Sayısı')
        
        # Aktif/Pasif dağılımı
        plt.subplot(2, 2, 3)
        aktif_sayisi = sum(1 for calisan, _ in calisanlar if calisan.aktif)
        pasif_sayisi = len(calisanlar) - aktif_sayisi
        
        plt.pie([aktif_sayisi, pasif_sayisi], 
                labels=['Aktif', 'Pasif'], 
                colors=['lightblue', 'lightcoral'],
                autopct='%1.1f%%')
        plt.title('Aktif/Pasif Çalışan Dağılımı')
        
        # İşe başlama yılları
        plt.subplot(2, 2, 4)
        yillar = {}
        for calisan, _ in calisanlar:
            if calisan.ise_baslama_tarihi:
                yil = calisan.ise_baslama_tarihi.year
                yillar[yil] = yillar.get(yil, 0) + 1
        
        if yillar:
            yil_listesi = sorted(yillar.keys())
            sayi_listesi = [yillar[yil] for yil in yil_listesi]
            
            plt.plot(yil_listesi, sayi_listesi, marker='o', color='purple')
            plt.title('Yıllara Göre İşe Başlama')
            plt.xlabel('Yıl')
            plt.ylabel('Çalışan Sayısı')
        
        plt.tight_layout()
        
        # Grafik kaydet
        grafik_adi = f"calisan_grafik_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        grafik_yolu = os.path.join(self.rapor_dizini, grafik_adi)
        plt.savefig(grafik_yolu, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Grafik raporu kaydedildi: {grafik_yolu}")
    
    def izin_raporu(self, baslangic_tarihi=None, bitis_tarihi=None):
        """
        İzin raporu oluşturur
        """
        try:
            query = self.session.query(Izin, Calisan).join(Calisan)
            
            if baslangic_tarihi:
                query = query.filter(Izin.talep_tarihi >= baslangic_tarihi)
            if bitis_tarihi:
                query = query.filter(Izin.talep_tarihi <= bitis_tarihi)
            
            izinler = query.all()
            
            if not izinler:
                print("Rapor için veri bulunamadı!")
                return
            
            # Metin raporu
            self._izin_metin_raporu(izinler)
            
            # Grafik raporu
            self._izin_grafik_raporu(izinler)
            
            print("İzin raporu başarıyla oluşturuldu!")
            
        except Exception as e:
            print(f"İzin raporu oluşturulurken hata: {e}")
    
    def _izin_metin_raporu(self, izinler):
        """İzin metin raporu oluşturur"""
        rapor_tarihi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        rapor_icerik = f"""
İZİN RAPORU
============
Rapor Tarihi: {rapor_tarihi}
Toplam İzin Talebi: {len(izinler)}

DETAYLI LİSTE
--------------
"""
        
        for izin, calisan in izinler:
            durum_renk = {
                'beklemede': 'BEKLEMEDE',
                'onaylandi': 'ONAYLANDI',
                'reddedildi': 'REDDEDİLDİ'
            }
            
            rapor_icerik += f"""
İzin ID: {izin.id}
Çalışan: {calisan.ad} {calisan.soyad}
İzin Tipi: {izin.izin_tipi}
Başlangıç: {izin.baslangic_tarihi}
Bitiş: {izin.bitis_tarihi}
Gün Sayısı: {izin.gun_sayisi}
Sebep: {izin.sebep}
Durum: {durum_renk.get(izin.durum, izin.durum)}
Talep Tarihi: {izin.talep_tarihi}
Onay Tarihi: {izin.onay_tarihi or 'Henüz onaylanmadı'}
----------------------------------------
"""
        
        # Dosyaya kaydet
        dosya_adi = f"izin_raporu_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        dosya_yolu = os.path.join(self.rapor_dizini, dosya_adi)
        
        with open(dosya_yolu, 'w', encoding='utf-8') as f:
            f.write(rapor_icerik)
        
        print(f"Metin raporu kaydedildi: {dosya_yolu}")
    
    def _izin_grafik_raporu(self, izinler):
        """İzin grafik raporu oluşturur"""
        # Plotly ile interaktif grafik
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('İzin Durumları', 'İzin Tipleri', 'Aylık İzin Dağılımı', 'Çalışan Bazında İzin Sayıları'),
            specs=[[{"type": "pie"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "bar"}]]
        )
        
        # İzin durumları
        durum_sayilari = {}
        for izin, _ in izinler:
            durum_sayilari[izin.durum] = durum_sayilari.get(izin.durum, 0) + 1
        
        fig.add_trace(
            go.Pie(labels=list(durum_sayilari.keys()), 
                   values=list(durum_sayilari.values()),
                   name="İzin Durumları"),
            row=1, col=1
        )
        
        # İzin tipleri
        tip_sayilari = {}
        for izin, _ in izinler:
            tip_sayilari[izin.izin_tipi] = tip_sayilari.get(izin.izin_tipi, 0) + 1
        
        fig.add_trace(
            go.Bar(x=list(tip_sayilari.keys()), 
                   y=list(tip_sayilari.values()),
                   name="İzin Tipleri"),
            row=1, col=2
        )
        
        # Aylık dağılım
        aylik_sayilar = {}
        for izin, _ in izinler:
            ay = izin.talep_tarihi.strftime('%Y-%m')
            aylik_sayilar[ay] = aylik_sayilar.get(ay, 0) + 1
        
        fig.add_trace(
            go.Bar(x=list(aylik_sayilar.keys()), 
                   y=list(aylik_sayilar.values()),
                   name="Aylık Dağılım"),
            row=2, col=1
        )
        
        # Çalışan bazında izin sayıları (en çok izin alan 10 çalışan)
        calisan_izin_sayilari = {}
        for izin, calisan in izinler:
            calisan_adi = f"{calisan.ad} {calisan.soyad}"
            calisan_izin_sayilari[calisan_adi] = calisan_izin_sayilari.get(calisan_adi, 0) + 1
        
        # En çok izin alan 10 çalışan
        en_cok_izin = sorted(calisan_izin_sayilari.items(), key=lambda x: x[1], reverse=True)[:10]
        
        if en_cok_izin:
            fig.add_trace(
                go.Bar(x=[item[0] for item in en_cok_izin], 
                       y=[item[1] for item in en_cok_izin],
                       name="Çalışan Bazında İzin"),
                row=2, col=2
            )
        
        fig.update_layout(height=800, showlegend=False, title_text="İzin Raporu - Grafik Analizi")
        
        # HTML olarak kaydet
        html_adi = f"izin_grafik_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        html_yolu = os.path.join(self.rapor_dizini, html_adi)
        fig.write_html(html_yolu)
        
        print(f"İnteraktif grafik kaydedildi: {html_yolu}")
    
    def maas_raporu(self, departman_id=None):
        """
        Maaş raporu oluşturur
        """
        try:
            query = self.session.query(MaasKaydi, Calisan, Departman).join(Calisan).join(Departman)
            
            if departman_id:
                query = query.filter(Calisan.departman_id == departman_id)
            
            maas_kayitlari = query.all()
            
            if not maas_kayitlari:
                print("Rapor için veri bulunamadı!")
                return
            
            # Metin raporu
            self._maas_metin_raporu(maas_kayitlari)
            
            # Grafik raporu
            self._maas_grafik_raporu(maas_kayitlari)
            
            print("Maaş raporu başarıyla oluşturuldu!")
            
        except Exception as e:
            print(f"Maaş raporu oluşturulurken hata: {e}")
    
    def _maas_metin_raporu(self, maas_kayitlari):
        """Maaş metin raporu oluşturur"""
        rapor_tarihi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # İstatistikler
        toplam_maas = sum(mk.maas_tutari for mk, _, _ in maas_kayitlari)
        ortalama_maas = toplam_maas / len(maas_kayitlari) if maas_kayitlari else 0
        max_maas = max(mk.maas_tutari for mk, _, _ in maas_kayitlari)
        min_maas = min(mk.maas_tutari for mk, _, _ in maas_kayitlari)
        
        rapor_icerik = f"""
MAAŞ RAPORU
============
Rapor Tarihi: {rapor_tarihi}
Toplam Kayıt Sayısı: {len(maas_kayitlari)}

İSTATİSTİKLER
--------------
Toplam Maaş: {toplam_maas:,.2f} TL
Ortalama Maaş: {ortalama_maas:,.2f} TL
En Yüksek Maaş: {max_maas:,.2f} TL
En Düşük Maaş: {min_maas:,.2f} TL

DETAYLI LİSTE
--------------
"""
        
        for maas_kaydi, calisan, departman in maas_kayitlari:
            rapor_icerik += f"""
Kayıt ID: {maas_kaydi.id}
Çalışan: {calisan.ad} {calisan.soyad}
Departman: {departman.ad}
Maaş Tutarı: {maas_kaydi.maas_tutari:,.2f} TL
Prim: {maas_kaydi.prim:,.2f} TL
Kesinti: {maas_kaydi.kesinti:,.2f} TL
Net Maaş: {maas_kaydi.net_maas:,.2f} TL
Ay/Yıl: {maas_kaydi.ay}/{maas_kaydi.yil}
Ödeme Tarihi: {maas_kaydi.odeme_tarihi}
----------------------------------------
"""
        
        # Dosyaya kaydet
        dosya_adi = f"maas_raporu_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        dosya_yolu = os.path.join(self.rapor_dizini, dosya_adi)
        
        with open(dosya_yolu, 'w', encoding='utf-8') as f:
            f.write(rapor_icerik)
        
        print(f"Metin raporu kaydedildi: {dosya_yolu}")
    
    def _maas_grafik_raporu(self, maas_kayitlari):
        """Maaş grafik raporu oluşturur"""
        # Pandas DataFrame oluştur
        data = []
        for mk, calisan, departman in maas_kayitlari:
            data.append({
                'Calisan': f"{calisan.ad} {calisan.soyad}",
                'Departman': departman.ad,
                'Maas': mk.maas_tutari,
                'Prim': mk.prim,
                'NetMaas': mk.net_maas,
                'Ay': mk.ay,
                'Yil': mk.yil
            })
        
        df = pd.DataFrame(data)
        
        # Plotly grafikleri
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Departman Bazında Ortalama Maaş', 'Maaş Dağılımı', 
                           'Aylık Maaş Trendi', 'Prim Dağılımı'),
            specs=[[{"type": "bar"}, {"type": "histogram"}],
                   [{"type": "scatter"}, {"type": "box"}]]
        )
        
        # Departman bazında ortalama maaş
        dept_maas = df.groupby('Departman')['Maas'].mean().reset_index()
        fig.add_trace(
            go.Bar(x=dept_maas['Departman'], y=dept_maas['Maas'],
                   name="Ortalama Maaş"),
            row=1, col=1
        )
        
        # Maaş dağılımı
        fig.add_trace(
            go.Histogram(x=df['Maas'], name="Maaş Dağılımı"),
            row=1, col=2
        )
        
        # Aylık trend
        aylik_trend = df.groupby(['Yil', 'Ay'])['Maas'].mean().reset_index()
        fig.add_trace(
            go.Scatter(x=[f"{row['Yil']}-{row['Ay']:02d}" for _, row in aylik_trend.iterrows()],
                       y=aylik_trend['Maas'],
                       mode='lines+markers',
                       name="Aylık Trend"),
            row=2, col=1
        )
        
        # Prim dağılımı
        fig.add_trace(
            go.Box(y=df['Prim'], name="Prim Dağılımı"),
            row=2, col=2
        )
        
        fig.update_layout(height=800, showlegend=False, title_text="Maaş Raporu - Grafik Analizi")
        
        # HTML olarak kaydet
        html_adi = f"maas_grafik_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        html_yolu = os.path.join(self.rapor_dizini, html_adi)
        fig.write_html(html_yolu)
        
        print(f"İnteraktif grafik kaydedildi: {html_yolu}")
    
    def performans_raporu(self, calisan_id=None):
        """
        Performans raporu oluşturur
        """
        try:
            query = self.session.query(PerformansDegerlendirme, Calisan).join(Calisan)
            
            if calisan_id:
                query = query.filter(PerformansDegerlendirme.calisan_id == calisan_id)
            
            performanslar = query.all()
            
            if not performanslar:
                print("Rapor için veri bulunamadı!")
                return
            
            # Metin raporu
            self._performans_metin_raporu(performanslar)
            
            # Grafik raporu
            self._performans_grafik_raporu(performanslar)
            
            print("Performans raporu başarıyla oluşturuldu!")
            
        except Exception as e:
            print(f"Performans raporu oluşturulurken hata: {e}")
    
    def _performans_metin_raporu(self, performanslar):
        """Performans metin raporu oluşturur"""
        rapor_tarihi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # İstatistikler
        puanlar = [p.puan for p, _ in performanslar]
        ortalama_puan = sum(puanlar) / len(puanlar) if puanlar else 0
        max_puan = max(puanlar) if puanlar else 0
        min_puan = min(puanlar) if puanlar else 0
        
        rapor_icerik = f"""
PERFORMANS DEĞERLENDİRME RAPORU
=================================
Rapor Tarihi: {rapor_tarihi}
Toplam Değerlendirme: {len(performanslar)}

İSTATİSTİKLER
--------------
Ortalama Puan: {ortalama_puan:.2f}
En Yüksek Puan: {max_puan}
En Düşük Puan: {min_puan}

DETAYLI LİSTE
--------------
"""
        
        for performans, calisan in performanslar:
            rapor_icerik += f"""
Değerlendirme ID: {performans.id}
Çalışan: {calisan.ad} {calisan.soyad}
Dönem: {performans.degerlendirme_periyodu}
Puan: {performans.puan}/100
Hedefler: {performans.hedefler}
Başarılar: {performans.basarilar}
Gelişim Alanları: {performans.gelisim_alanlari}
Değerlendirme Tarihi: {performans.degerlendirme_tarihi}
----------------------------------------
"""
        
        # Dosyaya kaydet
        dosya_adi = f"performans_raporu_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        dosya_yolu = os.path.join(self.rapor_dizini, dosya_adi)
        
        with open(dosya_yolu, 'w', encoding='utf-8') as f:
            f.write(rapor_icerik)
        
        print(f"Metin raporu kaydedildi: {dosya_adi}")
    
    def _performans_grafik_raporu(self, performanslar):
        """Performans grafik raporu oluşturur"""
        # Pandas DataFrame oluştur
        data = []
        for p, calisan in performanslar:
            data.append({
                'Calisan': f"{calisan.ad} {calisan.soyad}",
                'Puan': p.puan,
                'Donem': p.degerlendirme_periyodu,
                'Tarih': p.degerlendirme_tarihi
            })
        
        df = pd.DataFrame(data)
        
        # Plotly grafikleri
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Çalışan Performans Puanları', 'Performans Dağılımı', 
                           'Dönemsel Performans', 'Performans Trendi'),
            specs=[[{"type": "bar"}, {"type": "histogram"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )
        
        # Çalışan bazında puanlar
        fig.add_trace(
            go.Bar(x=df['Calisan'], y=df['Puan'],
                   name="Performans Puanları"),
            row=1, col=1
        )
        
        # Performans dağılımı
        fig.add_trace(
            go.Histogram(x=df['Puan'], name="Puan Dağılımı"),
            row=1, col=2
        )
        
        # Dönemsel performans
        donemsel = df.groupby('Donem')['Puan'].mean().reset_index()
        fig.add_trace(
            go.Bar(x=donemsel['Donem'], y=donemsel['Puan'],
                   name="Dönemsel Performans"),
            row=2, col=1
        )
        
        # Performans trendi
        df['Tarih'] = pd.to_datetime(df['Tarih'])
        df_sorted = df.sort_values('Tarih')
        fig.add_trace(
            go.Scatter(x=df_sorted['Tarih'], y=df_sorted['Puan'],
                       mode='lines+markers',
                       name="Performans Trendi"),
            row=2, col=2
        )
        
        fig.update_layout(height=800, showlegend=False, title_text="Performans Raporu - Grafik Analizi")
        
        # HTML olarak kaydet
        html_adi = f"performans_grafik_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        html_yolu = os.path.join(self.rapor_dizini, html_adi)
        fig.write_html(html_yolu)
        
        print(f"İnteraktif grafik kaydedildi: {html_yolu}")
    
    def genel_istatistik_raporu(self):
        """
        Genel sistem istatistikleri raporu
        """
        try:
            # Veri sayıları
            toplam_calisan = self.session.query(Calisan).count()
            aktif_calisan = self.session.query(Calisan).filter(Calisan.aktif == True).count()
            toplam_departman = self.session.query(Departman).count()
            toplam_kullanici = self.session.query(Kullanici).count()
            toplam_izin = self.session.query(Izin).count()
            toplam_proje = self.session.query(Proje).count()
            
            rapor_tarihi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            rapor_icerik = f"""
GENEL SİSTEM İSTATİSTİKLERİ
============================
Rapor Tarihi: {rapor_tarihi}

TEMEL İSTATİSTİKLER
-------------------
Toplam Çalışan: {toplam_calisan}
Aktif Çalışan: {aktif_calisan}
Pasif Çalışan: {toplam_calisan - aktif_calisan}
Toplam Departman: {toplam_departman}
Toplam Kullanıcı: {toplam_kullanici}
Toplam İzin Talebi: {toplam_izin}
Toplam Proje: {toplam_proje}

DEPARTMAN BAZINDA ÇALIŞAN SAYILARI
----------------------------------
"""
            
            # Departman bazında çalışan sayıları
            departman_calisan = self.session.query(Departman, Calisan).join(Calisan).all()
            departman_sayilari = {}
            
            for departman, calisan in departman_calisan:
                if departman.ad not in departman_sayilari:
                    departman_sayilari[departman.ad] = 0
                departman_sayilari[departman.ad] += 1
            
            for departman, sayi in departman_sayilari.items():
                rapor_icerik += f"{departman}: {sayi} çalışan\n"
            
            # Dosyaya kaydet
            dosya_adi = f"genel_istatistik_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            dosya_yolu = os.path.join(self.rapor_dizini, dosya_adi)
            
            with open(dosya_yolu, 'w', encoding='utf-8') as f:
                f.write(rapor_icerik)
            
            print(f"Genel istatistik raporu kaydedildi: {dosya_yolu}")
            
        except Exception as e:
            print(f"Genel istatistik raporu oluşturulurken hata: {e}")
    
    def rapor_listesi(self):
        """
        Oluşturulan raporları listeler
        """
        try:
            if not os.path.exists(self.rapor_dizini):
                print("Henüz rapor oluşturulmamış!")
                return
            
            dosyalar = os.listdir(self.rapor_dizini)
            
            if not dosyalar:
                print("Henüz rapor oluşturulmamış!")
                return
            
            print("\n" + "="*60)
            print("OLUŞTURULAN RAPORLAR")
            print("="*60)
            
            for dosya in sorted(dosyalar):
                dosya_yolu = os.path.join(self.rapor_dizini, dosya)
                dosya_boyutu = os.path.getsize(dosya_yolu)
                olusturma_tarihi = datetime.fromtimestamp(os.path.getctime(dosya_yolu))
                
                print(f"Dosya: {dosya}")
                print(f"Boyut: {dosya_boyutu:,} bytes")
                print(f"Oluşturma: {olusturma_tarihi.strftime('%Y-%m-%d %H:%M:%S')}")
                print("-" * 60)
            
        except Exception as e:
            print(f"Rapor listesi alınırken hata: {e}")
    
    def __del__(self):
        """Destructor - session'ı kapatır"""
        if hasattr(self, 'session'):
            self.session.close()

if __name__ == "__main__":
    # Test kodu
    rapor_olusturucu = RaporOlusturucu()
    print("Raporlama sistemi modülü yüklendi.")
