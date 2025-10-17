"""
Dosya İşlemleri Modülü

Bu modül sistemdeki dosya yükleme, kaydetme ve işleme
işlemlerini yönetir.

Özellikler:
- Dosya yükleme ve kaydetme
- Excel/CSV dosya işlemleri
- PDF rapor oluşturma
- Dosya formatı dönüştürme
- Güvenli dosya işlemleri
"""

import os
import shutil
import pandas as pd
from datetime import datetime
import json
import csv
from pathlib import Path
from veritabani import *
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows

class DosyaYoneticisi:
    """
    Dosya işlemlerini yöneten ana sınıf
    Singleton pattern kullanır
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DosyaYoneticisi, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.initialized = True
            self.session = SessionLocal()
            self.upload_dizini = "uploads"
            self.export_dizini = "exports"
            self._dizinleri_olustur()
    
    def _dizinleri_olustur(self):
        """Gerekli dizinleri oluşturur"""
        for dizin in [self.upload_dizini, self.export_dizini]:
            if not os.path.exists(dizin):
                os.makedirs(dizin)
    
    def dosya_yukle(self, dosya_yolu, hedef_dizin=None):
        """
        Dosya yükleme işlemi
        """
        try:
            if not os.path.exists(dosya_yolu):
                print(f"Dosya bulunamadı: {dosya_yolu}")
                return False
            
            # Hedef dizin belirleme
            if hedef_dizin is None:
                hedef_dizin = self.upload_dizini
            
            # Dosya adını güvenli hale getirme
            dosya_adi = os.path.basename(dosya_yolu)
            guvenli_adi = self._guvenli_dosya_adi(dosya_adi)
            
            # Hedef yol
            hedef_yol = os.path.join(hedef_dizin, guvenli_adi)
            
            # Dosya kopyalama
            shutil.copy2(dosya_yolu, hedef_yol)
            
            print(f"Dosya başarıyla yüklendi: {hedef_yol}")
            return hedef_yol
            
        except Exception as e:
            print(f"Dosya yüklenirken hata: {e}")
            return False
    
    def _guvenli_dosya_adi(self, dosya_adi):
        """
        Dosya adını güvenli hale getirir
        """
        # Özel karakterleri temizle
        guvenli_karakterler = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_"
        guvenli_adi = "".join(c for c in dosya_adi if c in guvenli_karakterler)
        
        # Boş ise varsayılan ad ver
        if not guvenli_adi:
            guvenli_adi = f"dosya_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return guvenli_adi
    
    def calisan_excel_export(self, departman_id=None):
        """
        Çalışan verilerini Excel formatında export eder
        """
        try:
            query = self.session.query(Calisan, Departman).join(Departman)
            
            if departman_id:
                query = query.filter(Calisan.departman_id == departman_id)
            
            calisanlar = query.all()
            
            if not calisanlar:
                print("Export için veri bulunamadı!")
                return False
            
            # DataFrame oluştur
            data = []
            for calisan, departman in calisanlar:
                data.append({
                    'ID': calisan.id,
                    'TC No': calisan.tc_no,
                    'Ad': calisan.ad,
                    'Soyad': calisan.soyad,
                    'Email': calisan.email,
                    'Telefon': calisan.telefon,
                    'Adres': calisan.adres,
                    'Doğum Tarihi': calisan.dogum_tarihi,
                    'İşe Başlama': calisan.ise_baslama_tarihi,
                    'Departman': departman.ad,
                    'Pozisyon': calisan.pozisyon,
                    'Maaş': calisan.maas,
                    'Aktif': 'Evet' if calisan.aktif else 'Hayır'
                })
            
            df = pd.DataFrame(data)
            
            # Excel dosyası oluştur
            dosya_adi = f"calisanlar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            dosya_yolu = os.path.join(self.export_dizini, dosya_adi)
            
            # Excel yazma
            with pd.ExcelWriter(dosya_yolu, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Çalışanlar', index=False)
                
                # Stil uygulama
                workbook = writer.book
                worksheet = writer.sheets['Çalışanlar']
                
                # Başlık stili
                header_font = Font(bold=True, color="FFFFFF")
                header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                
                for cell in worksheet[1]:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center")
                
                # Sütun genişlikleri
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            print(f"Excel dosyası oluşturuldu: {dosya_yolu}")
            return dosya_yolu
            
        except Exception as e:
            print(f"Excel export hatası: {e}")
            return False
    
    def calisan_csv_export(self, departman_id=None):
        """
        Çalışan verilerini CSV formatında export eder
        """
        try:
            query = self.session.query(Calisan, Departman).join(Departman)
            
            if departman_id:
                query = query.filter(Calisan.departman_id == departman_id)
            
            calisanlar = query.all()
            
            if not calisanlar:
                print("Export için veri bulunamadı!")
                return False
            
            # CSV dosyası oluştur
            dosya_adi = f"calisanlar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            dosya_yolu = os.path.join(self.export_dizini, dosya_adi)
            
            with open(dosya_yolu, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['ID', 'TC No', 'Ad', 'Soyad', 'Email', 'Telefon', 'Adres', 
                             'Doğum Tarihi', 'İşe Başlama', 'Departman', 'Pozisyon', 'Maaş', 'Aktif']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                
                for calisan, departman in calisanlar:
                    writer.writerow({
                        'ID': calisan.id,
                        'TC No': calisan.tc_no,
                        'Ad': calisan.ad,
                        'Soyad': calisan.soyad,
                        'Email': calisan.email,
                        'Telefon': calisan.telefon,
                        'Adres': calisan.adres,
                        'Doğum Tarihi': calisan.dogum_tarihi,
                        'İşe Başlama': calisan.ise_baslama_tarihi,
                        'Departman': departman.ad,
                        'Pozisyon': calisan.pozisyon,
                        'Maaş': calisan.maas,
                        'Aktif': 'Evet' if calisan.aktif else 'Hayır'
                    })
            
            print(f"CSV dosyası oluşturuldu: {dosya_yolu}")
            return dosya_yolu
            
        except Exception as e:
            print(f"CSV export hatası: {e}")
            return False
    
    def calisan_excel_import(self, dosya_yolu):
        """
        Excel dosyasından çalışan verilerini import eder
        """
        try:
            if not os.path.exists(dosya_yolu):
                print(f"Dosya bulunamadı: {dosya_yolu}")
                return False
            
            # Excel dosyasını oku
            df = pd.read_excel(dosya_yolu)
            
            # Gerekli sütunları kontrol et
            gerekli_sutunlar = ['Ad', 'Soyad', 'TC No', 'Email', 'Departman']
            eksik_sutunlar = [sutun for sutun in gerekli_sutunlar if sutun not in df.columns]
            
            if eksik_sutunlar:
                print(f"Eksik sütunlar: {eksik_sutunlar}")
                return False
            
            # Departmanları al
            departmanlar = {dept.ad: dept.id for dept in self.session.query(Departman).all()}
            
            basarili = 0
            hatali = 0
            
            for index, row in df.iterrows():
                try:
                    # Departman ID'sini bul
                    departman_adi = row['Departman']
                    departman_id = departmanlar.get(departman_adi)
                    
                    if not departman_id:
                        print(f"Geçersiz departman: {departman_adi} (Satır {index + 2})")
                        hatali += 1
                        continue
                    
                    # Çalışan oluştur
                    calisan = Calisan(
                        tc_no=str(row['TC No']),
                        ad=row['Ad'],
                        soyad=row['Soyad'],
                        email=row['Email'],
                        telefon=row.get('Telefon', ''),
                        adres=row.get('Adres', ''),
                        dogum_tarihi=row.get('Doğum Tarihi'),
                        ise_baslama_tarihi=row.get('İşe Başlama', date.today()),
                        pozisyon=row.get('Pozisyon', ''),
                        maas=float(row.get('Maaş', 0)),
                        departman_id=departman_id,
                        aktif=True
                    )
                    
                    self.session.add(calisan)
                    basarili += 1
                    
                except Exception as e:
                    print(f"Satır {index + 2} işlenirken hata: {e}")
                    hatali += 1
            
            self.session.commit()
            
            print(f"Import tamamlandı: {basarili} başarılı, {hatali} hatalı")
            return True
            
        except Exception as e:
            self.session.rollback()
            print(f"Excel import hatası: {e}")
            return False
    
    def izin_excel_export(self, baslangic_tarihi=None, bitis_tarihi=None):
        """
        İzin verilerini Excel formatında export eder
        """
        try:
            query = self.session.query(Izin, Calisan).join(Calisan)
            
            if baslangic_tarihi:
                query = query.filter(Izin.talep_tarihi >= baslangic_tarihi)
            if bitis_tarihi:
                query = query.filter(Izin.talep_tarihi <= bitis_tarihi)
            
            izinler = query.all()
            
            if not izinler:
                print("Export için veri bulunamadı!")
                return False
            
            # DataFrame oluştur
            data = []
            for izin, calisan in izinler:
                data.append({
                    'ID': izin.id,
                    'Çalışan': f"{calisan.ad} {calisan.soyad}",
                    'İzin Tipi': izin.izin_tipi,
                    'Başlangıç': izin.baslangic_tarihi,
                    'Bitiş': izin.bitis_tarihi,
                    'Gün Sayısı': izin.gun_sayisi,
                    'Sebep': izin.sebep,
                    'Durum': izin.durum,
                    'Talep Tarihi': izin.talep_tarihi,
                    'Onay Tarihi': izin.onay_tarihi
                })
            
            df = pd.DataFrame(data)
            
            # Excel dosyası oluştur
            dosya_adi = f"izinler_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            dosya_yolu = os.path.join(self.export_dizini, dosya_adi)
            
            with pd.ExcelWriter(dosya_yolu, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='İzinler', index=False)
                
                # Stil uygulama
                workbook = writer.book
                worksheet = writer.sheets['İzinler']
                
                # Başlık stili
                header_font = Font(bold=True, color="FFFFFF")
                header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                
                for cell in worksheet[1]:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center")
                
                # Sütun genişlikleri
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            print(f"Excel dosyası oluşturuldu: {dosya_yolu}")
            return dosya_yolu
            
        except Exception as e:
            print(f"Excel export hatası: {e}")
            return False
    
    def maas_excel_export(self, departman_id=None, ay=None, yil=None):
        """
        Maaş verilerini Excel formatında export eder
        """
        try:
            query = self.session.query(MaasKaydi, Calisan, Departman).join(Calisan).join(Departman)
            
            if departman_id:
                query = query.filter(Calisan.departman_id == departman_id)
            if ay:
                query = query.filter(MaasKaydi.ay == ay)
            if yil:
                query = query.filter(MaasKaydi.yil == yil)
            
            maas_kayitlari = query.all()
            
            if not maas_kayitlari:
                print("Export için veri bulunamadı!")
                return False
            
            # DataFrame oluştur
            data = []
            for mk, calisan, departman in maas_kayitlari:
                data.append({
                    'ID': mk.id,
                    'Çalışan': f"{calisan.ad} {calisan.soyad}",
                    'Departman': departman.ad,
                    'Maaş Tutarı': mk.maas_tutari,
                    'Prim': mk.prim,
                    'Kesinti': mk.kesinti,
                    'Net Maaş': mk.net_maas,
                    'Ay': mk.ay,
                    'Yıl': mk.yil,
                    'Ödeme Tarihi': mk.odeme_tarihi,
                    'Açıklama': mk.aciklama
                })
            
            df = pd.DataFrame(data)
            
            # Excel dosyası oluştur
            dosya_adi = f"maaslar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            dosya_yolu = os.path.join(self.export_dizini, dosya_adi)
            
            with pd.ExcelWriter(dosya_yolu, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Maaşlar', index=False)
                
                # Stil uygulama
                workbook = writer.book
                worksheet = writer.sheets['Maaşlar']
                
                # Başlık stili
                header_font = Font(bold=True, color="FFFFFF")
                header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                
                for cell in worksheet[1]:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center")
                
                # Sütun genişlikleri
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            print(f"Excel dosyası oluşturuldu: {dosya_yolu}")
            return dosya_yolu
            
        except Exception as e:
            print(f"Excel export hatası: {e}")
            return False
    
    def json_export(self, tablo_adi, filtre=None):
        """
        Veritabanı tablosunu JSON formatında export eder
        """
        try:
            # Tablo sınıfını bul
            tablo_sinifi = None
            for sinif in [Kullanici, KullaniciProfil, Departman, Calisan, 
                          Proje, Izin, MaasKaydi, PerformansDegerlendirme]:
                if sinif.__tablename__ == tablo_adi:
                    tablo_sinifi = sinif
                    break
            
            if not tablo_sinifi:
                print(f"Geçersiz tablo adı: {tablo_adi}")
                return False
            
            # Verileri al
            query = self.session.query(tablo_sinifi)
            if filtre:
                query = query.filter(filtre)
            
            veriler = query.all()
            
            if not veriler:
                print("Export için veri bulunamadı!")
                return False
            
            # JSON'a dönüştür
            json_data = []
            for veri in veriler:
                json_data.append({
                    column.name: getattr(veri, column.name)
                    for column in veri.__table__.columns
                })
            
            # JSON dosyası oluştur
            dosya_adi = f"{tablo_adi}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            dosya_yolu = os.path.join(self.export_dizini, dosya_adi)
            
            with open(dosya_yolu, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, ensure_ascii=False, indent=2, default=str)
            
            print(f"JSON dosyası oluşturuldu: {dosya_yolu}")
            return dosya_yolu
            
        except Exception as e:
            print(f"JSON export hatası: {e}")
            return False
    
    def dosya_listesi(self, dizin=None):
        """
        Belirtilen dizindeki dosyaları listeler
        """
        try:
            if dizin is None:
                dizin = self.export_dizini
            
            if not os.path.exists(dizin):
                print(f"Dizin bulunamadı: {dizin}")
                return
            
            dosyalar = os.listdir(dizin)
            
            if not dosyalar:
                print("Dizinde dosya bulunamadı!")
                return
            
            print(f"\n{dizin} dizinindeki dosyalar:")
            print("="*60)
            
            for dosya in sorted(dosyalar):
                dosya_yolu = os.path.join(dizin, dosya)
                dosya_boyutu = os.path.getsize(dosya_yolu)
                olusturma_tarihi = datetime.fromtimestamp(os.path.getctime(dosya_yolu))
                
                print(f"Dosya: {dosya}")
                print(f"Boyut: {dosya_boyutu:,} bytes")
                print(f"Oluşturma: {olusturma_tarihi.strftime('%Y-%m-%d %H:%M:%S')}")
                print("-" * 60)
            
        except Exception as e:
            print(f"Dosya listesi alınırken hata: {e}")
    
    def dosya_sil(self, dosya_yolu):
        """
        Belirtilen dosyayı siler
        """
        try:
            if not os.path.exists(dosya_yolu):
                print(f"Dosya bulunamadı: {dosya_yolu}")
                return False
            
            os.remove(dosya_yolu)
            print(f"Dosya silindi: {dosya_yolu}")
            return True
            
        except Exception as e:
            print(f"Dosya silinirken hata: {e}")
            return False
    
    def dizin_temizle(self, dizin=None):
        """
        Belirtilen dizindeki tüm dosyaları siler
        """
        try:
            if dizin is None:
                dizin = self.export_dizini
            
            if not os.path.exists(dizin):
                print(f"Dizin bulunamadı: {dizin}")
                return False
            
            dosyalar = os.listdir(dizin)
            
            if not dosyalar:
                print("Dizinde silinecek dosya yok!")
                return True
            
            silinen = 0
            for dosya in dosyalar:
                dosya_yolu = os.path.join(dizin, dosya)
                try:
                    os.remove(dosya_yolu)
                    silinen += 1
                except Exception as e:
                    print(f"Dosya silinemedi {dosya}: {e}")
            
            print(f"{silinen} dosya silindi!")
            return True
            
        except Exception as e:
            print(f"Dizin temizlenirken hata: {e}")
            return False
    
    def __del__(self):
        """Destructor - session'ı kapatır"""
        if hasattr(self, 'session'):
            self.session.close()

if __name__ == "__main__":
    # Test kodu
    dosya_yoneticisi = DosyaYoneticisi()
    print("Dosya işlemleri modülü yüklendi.")
