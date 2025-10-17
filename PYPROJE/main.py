"""
İnsan Kaynakları Yönetim Sistemi - Ana Program

Bu dosya sistemin ana giriş noktasıdır. Kullanıcı girişi,
menü yönetimi ve temel program akışını kontrol eder.

Özellikler:
- Kullanıcı girişi ve kayıt sistemi
- Rol bazlı menü sistemi
- Temiz kod prensipleri
- Modüler yapı
"""

import os
import sys
from datetime import datetime, date
from veritabani import veritabani_olustur, varsayilan_verileri_ekle, SessionLocal
from kullanici import KimlikDogrulama, AdminKullanici, HRUzmanKullanici, StandartKullanici
from veritabani import Kullanici, KullaniciProfil, Departman, Calisan, Izin

class HRSistem:
    """
    Ana sistem sınıfı - tüm sistem işlemlerini koordine eder
    Singleton pattern kullanır
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(HRSistem, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.initialized = True
            self.kimlik_dogrulama = KimlikDogrulama()
            self.aktif_kullanici = None
    
    def sistem_baslat(self):
        """
        Sistemi başlatır ve gerekli kontrolleri yapar
        """
        print("="*60)
        print("İNSAN KAYNAKLARI YÖNETİM SİSTEMİ")
        print("="*60)
        print("Sistem başlatılıyor...")
        
        # Veritabanı kontrolü
        if not os.path.exists("hr_sistem.db"):
            print("Veritabanı bulunamadı. Oluşturuluyor...")
            veritabani_olustur()
            varsayilan_verileri_ekle()
            print("Veritabanı başarıyla oluşturuldu!")
        else:
            print("Veritabanı bağlantısı başarılı!")
        
        print("Sistem hazır!")
        print("="*60)
    
    def giris_ekrani(self):
        """
        Kullanıcı giriş ekranını gösterir
        """
        while True:
            print("\n" + "="*40)
            print("GİRİŞ EKRANI")
            print("="*40)
            print("1. Giriş Yap")
            print("2. Yeni Kullanıcı Kaydı")
            print("3. Sistem Hakkında")
            print("0. Çıkış")
            print("="*40)
            
            secim = input("Seçiminizi yapın (0-3): ").strip()
            
            if secim == "1":
                self.kullanici_giris()
            elif secim == "2":
                self.kullanici_kayit()
            elif secim == "3":
                self.sistem_hakkinda()
            elif secim == "0":
                print("Sistemden çıkılıyor...")
                sys.exit(0)
            else:
                print("Geçersiz seçim! Lütfen 0-3 arası bir değer girin.")
    
    def kullanici_giris(self):
        """
        Kullanıcı giriş işlemini gerçekleştirir
        """
        print("\n" + "-"*30)
        print("KULLANICI GİRİŞİ")
        print("-"*30)
        
        kullanici_adi = input("Kullanıcı Adı: ").strip()
        sifre = input("Şifre: ").strip()
        
        if not kullanici_adi or not sifre:
            print("Kullanıcı adı ve şifre boş olamaz!")
            return
        
        # Kimlik doğrulama
        self.aktif_kullanici = self.kimlik_dogrulama.giris_yap(kullanici_adi, sifre)
        
        if self.aktif_kullanici:
            print(f"\nHoş geldiniz, {self.aktif_kullanici.kullanici_adi}!")
            print(f"Rol: {self.aktif_kullanici.rol}")
            self.ana_menu()
        else:
            print("Giriş başarısız! Kullanıcı adı veya şifre hatalı.")
    
    def kullanici_kayit(self):
        """
        Yeni kullanıcı kaydı oluşturur
        """
        print("\n" + "-"*30)
        print("YENİ KULLANICI KAYDI")
        print("-"*30)
        
        # Admin kontrolü
        print("Yeni kullanıcı oluşturmak için admin girişi gereklidir.")
        admin_adi = input("Admin Kullanıcı Adı: ").strip()
        admin_sifre = input("Admin Şifre: ").strip()
        
        admin_kullanici = self.kimlik_dogrulama.giris_yap(admin_adi, admin_sifre)
        
        if not admin_kullanici or not isinstance(admin_kullanici, AdminKullanici):
            print("Admin yetkisi gereklidir!")
            return
        
        # Yeni kullanıcı bilgileri
        print("\nYeni kullanıcı bilgilerini girin:")
        yeni_kullanici_adi = input("Kullanıcı Adı: ").strip()
        yeni_sifre = input("Şifre: ").strip()
        
        print("\nKullanıcı Rolleri:")
        print("1. Admin")
        print("2. HR Uzmanı")
        print("3. Standart Kullanıcı")
        
        rol_secim = input("Rol seçimi (1-3): ").strip()
        rol_map = {"1": "admin", "2": "hr_uzmani", "3": "standart"}
        rol = rol_map.get(rol_secim)
        
        if not rol:
            print("Geçersiz rol seçimi!")
            return
        
        # Profil bilgileri
        print("\nProfil bilgilerini girin:")
        profil_bilgileri = {
            "ad": input("Ad: ").strip(),
            "soyad": input("Soyad: ").strip(),
            "email": input("Email: ").strip(),
            "telefon": input("Telefon (opsiyonel): ").strip(),
            "adres": input("Adres (opsiyonel): ").strip()
        }
        
        # Kullanıcı oluştur
        if admin_kullanici.kullanici_olustur(yeni_kullanici_adi, yeni_sifre, rol, profil_bilgileri):
            print("Kullanıcı başarıyla oluşturuldu!")
        else:
            print("Kullanıcı oluşturulamadı!")
    
    def sistem_hakkinda(self):
        """
        Sistem hakkında bilgi gösterir
        """
        print("\n" + "="*50)
        print("SİSTEM HAKKINDA")
        print("="*50)
        print("İnsan Kaynakları Yönetim Sistemi v1.0")
        print("Python ile geliştirilmiştir.")
        print("\nÖzellikler:")
        print("- Kullanıcı yönetimi (Admin, HR Uzmanı, Standart)")
        print("- Çalışan kayıtları ve bilgi yönetimi")
        print("- Departman yönetimi")
        print("- İzin takibi ve onay sistemi")
        print("- Maaş yönetimi")
        print("- Performans değerlendirmeleri")
        print("- Raporlama sistemi")
        print("- Grafik destekli raporlar")
        print("- Dosya işlemleri")
        print("\nTeknik Özellikler:")
        print("- SQLAlchemy ORM")
        print("- Nesne yönelimli programlama")
        print("- Modüler yapı")
        print("- Güvenli şifre hashleme")
        print("="*50)
    
    def ana_menu(self):
        """
        Ana menü sistemini yönetir
        """
        while True:
            try:
                # Kullanıcı tipine göre menü göster
                self.aktif_kullanici.menu_goster()
                
                secim = input("\nSeçiminizi yapın: ").strip()
                
                # Rol bazlı işlem yönlendirme
                if isinstance(self.aktif_kullanici, AdminKullanici):
                    self.admin_islemleri(secim)
                elif isinstance(self.aktif_kullanici, HRUzmanKullanici):
                    self.hr_islemleri(secim)
                elif isinstance(self.aktif_kullanici, StandartKullanici):
                    self.standart_islemleri(secim)
                
                if secim == "0":
                    self.cikis_yap()
                    break
                    
            except KeyboardInterrupt:
                print("\n\nProgram sonlandırılıyor...")
                self.cikis_yap()
                break
            except Exception as e:
                print(f"Bir hata oluştu: {e}")
                input("Devam etmek için Enter'a basın...")
    
    def admin_islemleri(self, secim):
        """
        Admin kullanıcısı işlemlerini yönetir
        """
        if secim == "1":
            self.kullanici_yonetimi()
        elif secim == "2":
            self.departman_yonetimi()
        elif secim == "3":
            self.calisan_yonetimi()
        elif secim == "4":
            self.izin_yonetimi()
        elif secim == "5":
            self.maas_yonetimi()
        elif secim == "6":
            self.performans_yonetimi()
        elif secim == "7":
            self.raporlar()
        elif secim == "8":
            self.sistem_ayarlari()
        elif secim == "9":
            self.veri_yedekleme()
        elif secim == "10":
            self.islem_kayitlari()
        else:
            print("Geçersiz seçim!")
    
    def hr_islemleri(self, secim):
        """
        HR Uzmanı işlemlerini yönetir
        """
        if secim == "1":
            self.calisan_yonetimi()
        elif secim == "2":
            self.izin_yonetimi()
        elif secim == "3":
            self.performans_yonetimi()
        elif secim == "4":
            self.departman_bilgileri()
        elif secim == "5":
            self.hr_raporlari()
        elif secim == "6":
            self.izin_onaylama()
        else:
            print("Geçersiz seçim!")
    
    def standart_islemleri(self, secim):
        """
        Standart kullanıcı işlemlerini yönetir
        """
        if secim == "1":
            self.aktif_kullanici.kendi_bilgilerini_goster()
        elif secim == "2":
            self.izin_talebi_olustur()
        elif secim == "3":
            self.izin_gecmisi()
        elif secim == "4":
            self.maas_bilgileri()
        elif secim == "5":
            self.performans_bilgileri()
        else:
            print("Geçersiz seçim!")
    
    def kullanici_yonetimi(self):
        """
        Kullanıcı yönetimi işlemleri
        """
        print("\n" + "="*40)
        print("KULLANICI YÖNETİMİ")
        print("="*40)
        print("1. Kullanıcıları Listele")
        print("2. Yeni Kullanıcı Ekle")
        print("3. Kullanıcı Düzenle")
        print("4. Kullanıcı Sil")
        print("0. Geri")
        
        secim = input("Seçiminizi yapın: ").strip()
        
        if secim == "1":
            self.aktif_kullanici.kullanici_listele()
        elif secim == "2":
            self.yeni_kullanici_ekle()
        elif secim == "3":
            print("Kullanıcı düzenleme özelliği geliştirilecek.")
        elif secim == "4":
            print("Kullanıcı silme özelliği geliştirilecek.")
        elif secim == "0":
            return
        else:
            print("Geçersiz seçim!")
    
    def yeni_kullanici_ekle(self):
        """
        Yeni kullanıcı ekleme işlemi
        """
        print("\nYeni kullanıcı bilgilerini girin:")
        
        kullanici_adi = input("Kullanıcı Adı: ").strip()
        sifre = input("Şifre: ").strip()
        
        print("\nKullanıcı Rolleri:")
        print("1. Admin")
        print("2. HR Uzmanı")
        print("3. Standart Kullanıcı")
        
        rol_secim = input("Rol seçimi (1-3): ").strip()
        rol_map = {"1": "admin", "2": "hr_uzmani", "3": "standart"}
        rol = rol_map.get(rol_secim)
        
        if not rol:
            print("Geçersiz rol seçimi!")
            return
        
        profil_bilgileri = {
            "ad": input("Ad: ").strip(),
            "soyad": input("Soyad: ").strip(),
            "email": input("Email: ").strip(),
            "telefon": input("Telefon (opsiyonel): ").strip(),
            "adres": input("Adres (opsiyonel): ").strip()
        }
        
        if self.aktif_kullanici.kullanici_olustur(kullanici_adi, sifre, rol, profil_bilgileri):
            print("Kullanıcı başarıyla oluşturuldu!")
        else:
            print("Kullanıcı oluşturulamadı!")
    
    def departman_yonetimi(self):
        """
        Departman yönetimi işlemleri
        """
        print("\nDepartman yönetimi özelliği geliştirilecek.")
    
    def calisan_yonetimi(self):
        """
        Çalışan yönetimi işlemleri
        """
        print("\nÇalışan yönetimi özelliği geliştirilecek.")
    
    def izin_yonetimi(self):
        """
        İzin yönetimi işlemleri
        """
        print("\nİzin yönetimi özelliği geliştirilecek.")
    
    def maas_yonetimi(self):
        """
        Maaş yönetimi işlemleri
        """
        print("\nMaaş yönetimi özelliği geliştirilecek.")
    
    def performans_yonetimi(self):
        """
        Performans yönetimi işlemleri
        """
        print("\nPerformans yönetimi özelliği geliştirilecek.")
    
    def raporlar(self):
        """
        Raporlama işlemleri
        """
        print("\nRaporlama özelliği geliştirilecek.")
    
    def sistem_ayarlari(self):
        """
        Sistem ayarları işlemleri
        """
        print("\nSistem ayarları özelliği geliştirilecek.")
    
    def veri_yedekleme(self):
        """
        Veri yedekleme işlemleri
        """
        print("\nVeri yedekleme özelliği geliştirilecek.")
    
    def islem_kayitlari(self):
        """
        İşlem kayıtları görüntüleme
        """
        print("\nİşlem kayıtları özelliği geliştirilecek.")
    
    def departman_bilgileri(self):
        """
        Departman bilgilerini görüntüleme
        """
        print("\nDepartman bilgileri özelliği geliştirilecek.")
    
    def hr_raporlari(self):
        """
        HR raporları görüntüleme
        """
        print("\nHR raporları özelliği geliştirilecek.")
    
    def izin_onaylama(self):
        """
        İzin onaylama işlemleri
        """
        print("\nİzin onaylama özelliği geliştirilecek.")
    
    def izin_talebi_olustur(self):
        """
        İzin talebi oluşturma
        """
        print("\nİzin talebi oluşturma özelliği geliştirilecek.")
    
    def izin_gecmisi(self):
        """
        İzin geçmişi görüntüleme
        """
        print("\nİzin geçmişi özelliği geliştirilecek.")
    
    def maas_bilgileri(self):
        """
        Maaş bilgileri görüntüleme
        """
        print("\nMaaş bilgileri özelliği geliştirilecek.")
    
    def performans_bilgileri(self):
        """
        Performans bilgileri görüntüleme
        """
        print("\nPerformans bilgileri özelliği geliştirilecek.")
    
    def cikis_yap(self):
        """
        Sistem çıkış işlemi
        """
        if self.aktif_kullanici:
            self.kimlik_dogrulama.cikis_yap()
            print(f"\nGüle güle, {self.aktif_kullanici.kullanici_adi}!")
            self.aktif_kullanici = None

def main():
    """
    Ana program fonksiyonu
    """
    try:
        # Sistem başlatma
        hr_sistem = HRSistem()
        hr_sistem.sistem_baslat()
        
        # Giriş ekranı
        hr_sistem.giris_ekrani()
        
    except KeyboardInterrupt:
        print("\n\nProgram kullanıcı tarafından sonlandırıldı.")
    except Exception as e:
        print(f"\nKritik hata: {e}")
        print("Program sonlandırılıyor...")
    finally:
        print("İnsan Kaynakları Yönetim Sistemi kapatıldı.")

if __name__ == "__main__":
    main()
