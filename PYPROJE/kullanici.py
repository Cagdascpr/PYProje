"""
Kullanıcı Yönetimi Modülü

Bu modül nesne yönelimli programlama prensiplerini kullanarak
farklı kullanıcı tiplerini yönetir. Soyut sınıflar, kapsülleme,
çok biçimlilik ve kalıtım prensipleri uygulanmıştır.

Kullanıcı Tipleri:
- Admin: Tam yetki
- HR Uzmanı: HR işlemleri
- Standart Kullanıcı: Sınırlı yetki
"""

from abc import ABC, abstractmethod
from veritabani import *
from datetime import datetime
import os

class KullaniciBase(ABC):
    """
    Soyut kullanıcı sınıfı - tüm kullanıcı tiplerinin temel sınıfı
    Abstract Base Class (ABC) kullanarak soyut sınıf oluşturulmuştur
    """
    
    def __init__(self, kullanici_adi, sifre, rol):
        """
        Kullanıcı temel özelliklerini başlatır
        Kapsülleme prensibi uygulanmıştır
        """
        self._kullanici_adi = kullanici_adi
        self._sifre = sifre
        self._rol = rol
        self._giris_tarihi = None
        self._aktif = True
    
    @property
    def kullanici_adi(self):
        """Kullanıcı adına erişim sağlar (kapsülleme)"""
        return self._kullanici_adi
    
    @property
    def rol(self):
        """Kullanıcı rolüne erişim sağlar (kapsülleme)"""
        return self._rol
    
    @property
    def aktif(self):
        """Kullanıcı aktiflik durumuna erişim sağlar (kapsülleme)"""
        return self._aktif
    
    def giris_yap(self):
        """Kullanıcı giriş işlemini gerçekleştirir"""
        self._giris_tarihi = datetime.now()
        self._aktif = True
        self._islem_kaydet("Giriş yapıldı")
    
    def cikis_yap(self):
        """Kullanıcı çıkış işlemini gerçekleştirir"""
        self._islem_kaydet("Çıkış yapıldı")
        self._aktif = False
    
    def _islem_kaydet(self, islem_aciklamasi):
        """
        Kullanıcı işlemlerini veritabanında kaydeder
        Private method - kapsülleme prensibi
        """
        session = SessionLocal()
        try:
            kullanici = session.query(Kullanici).filter(
                Kullanici.kullanici_adi == self._kullanici_adi
            ).first()
            
            if kullanici:
                islem_kaydi = IslemKaydi(
                    kullanici_id=kullanici.id,
                    islem_tipi="Sistem İşlemi",
                    islem_aciklamasi=islem_aciklamasi,
                    tarih_saat=datetime.now()
                )
                session.add(islem_kaydi)
                session.commit()
        except Exception as e:
            session.rollback()
            print(f"İşlem kaydedilemedi: {e}")
        finally:
            session.close()
    
    @abstractmethod
    def menu_goster(self):
        """
        Soyut method - her kullanıcı tipinin kendi menüsü olmalı
        Çok biçimlilik prensibi için kullanılır
        """
        pass
    
    @abstractmethod
    def yetki_kontrol(self, islem):
        """
        Soyut method - kullanıcı yetkilerini kontrol eder
        Her kullanıcı tipi kendi yetki kontrolünü yapar
        """
        pass

class AdminKullanici(KullaniciBase):
    """
    Admin kullanıcı sınıfı - tam yetkiye sahip
    KullanıcıBase sınıfından kalıtım alır
    """
    
    def __init__(self, kullanici_adi, sifre):
        super().__init__(kullanici_adi, sifre, "admin")
        self._yetkiler = [
            "kullanici_yonetimi", "departman_yonetimi", "calisan_yonetimi",
            "izin_yonetimi", "maas_yonetimi", "performans_yonetimi",
            "rapor_gorme", "sistem_ayarlari", "veri_yedekleme"
        ]
    
    def menu_goster(self):
        """Admin kullanıcısı için menü gösterir"""
        print("\n" + "="*50)
        print("ADMİN PANELİ")
        print("="*50)
        print("1. Kullanıcı Yönetimi")
        print("2. Departman Yönetimi")
        print("3. Çalışan Yönetimi")
        print("4. İzin Yönetimi")
        print("5. Maaş Yönetimi")
        print("6. Performans Değerlendirmeleri")
        print("7. Raporlar")
        print("8. Sistem Ayarları")
        print("9. Veri Yedekleme")
        print("10. İşlem Kayıtları")
        print("0. Çıkış")
        print("="*50)
    
    def yetki_kontrol(self, islem):
        """Admin için tüm işlemler yetkili"""
        return True
    
    def kullanici_olustur(self, yeni_kullanici_adi, sifre, rol, profil_bilgileri):
        """Yeni kullanıcı oluşturur"""
        if not self.yetki_kontrol("kullanici_yonetimi"):
            return False
        
        session = SessionLocal()
        try:
            # Kullanıcı kontrolü
            mevcut_kullanici = session.query(Kullanici).filter(
                Kullanici.kullanici_adi == yeni_kullanici_adi
            ).first()
            
            if mevcut_kullanici:
                print("Bu kullanıcı adı zaten kullanılıyor!")
                return False
            
            # Yeni kullanıcı oluştur
            yeni_kullanici = Kullanici(
                kullanici_adi=yeni_kullanici_adi,
                sifre_hash=Kullanici.sifre_hashle(sifre),
                rol=rol
            )
            session.add(yeni_kullanici)
            session.flush()  # ID'yi almak için
            
            # Profil oluştur
            profil = KullaniciProfil(
                kullanici_id=yeni_kullanici.id,
                ad=profil_bilgileri["ad"],
                soyad=profil_bilgileri["soyad"],
                email=profil_bilgileri["email"],
                telefon=profil_bilgileri.get("telefon", ""),
                adres=profil_bilgileri.get("adres", "")
            )
            session.add(profil)
            session.commit()
            
            self._islem_kaydet(f"Yeni kullanıcı oluşturuldu: {yeni_kullanici_adi}")
            print(f"Kullanıcı '{yeni_kullanici_adi}' başarıyla oluşturuldu!")
            return True
            
        except Exception as e:
            session.rollback()
            print(f"Kullanıcı oluşturulurken hata: {e}")
            return False
        finally:
            session.close()
    
    def kullanici_listele(self):
        """Tüm kullanıcıları listeler"""
        session = SessionLocal()
        try:
            kullanicilar = session.query(Kullanici, KullaniciProfil).join(
                KullaniciProfil, Kullanici.id == KullaniciProfil.kullanici_id
            ).all()
            
            print("\n" + "-"*80)
            print("KULLANICI LİSTESİ")
            print("-"*80)
            print(f"{'ID':<5} {'Kullanıcı Adı':<20} {'Ad Soyad':<25} {'Rol':<15} {'Aktif':<8}")
            print("-"*80)
            
            for kullanici, profil in kullanicilar:
                print(f"{kullanici.id:<5} {kullanici.kullanici_adi:<20} "
                      f"{profil.ad + ' ' + profil.soyad:<25} {kullanici.rol:<15} "
                      f"{'Evet' if kullanici.aktif else 'Hayır':<8}")
            
            print("-"*80)
            
        except Exception as e:
            print(f"Kullanıcılar listelenirken hata: {e}")
        finally:
            session.close()

class HRUzmanKullanici(KullaniciBase):
    """
    HR Uzmanı kullanıcı sınıfı - HR işlemleri yetkisi
    KullanıcıBase sınıfından kalıtım alır
    """
    
    def __init__(self, kullanici_adi, sifre):
        super().__init__(kullanici_adi, sifre, "hr_uzmani")
        self._yetkiler = [
            "calisan_yonetimi", "izin_yonetimi", "performans_yonetimi",
            "rapor_gorme", "departman_gorme"
        ]
    
    def menu_goster(self):
        """HR Uzmanı için menü gösterir"""
        print("\n" + "="*50)
        print("HR UZMANI PANELİ")
        print("="*50)
        print("1. Çalışan Yönetimi")
        print("2. İzin Yönetimi")
        print("3. Performans Değerlendirmeleri")
        print("4. Departman Bilgileri")
        print("5. HR Raporları")
        print("6. İzin Taleplerini Onayla")
        print("0. Çıkış")
        print("="*50)
    
    def yetki_kontrol(self, islem):
        """HR Uzmanı yetkilerini kontrol eder"""
        return islem in self._yetkiler
    
    def calisan_ekle(self, calisan_bilgileri):
        """Yeni çalışan ekler"""
        if not self.yetki_kontrol("calisan_yonetimi"):
            print("Bu işlem için yetkiniz bulunmuyor!")
            return False
        
        session = SessionLocal()
        try:
            # TC kontrolü
            mevcut_calisan = session.query(Calisan).filter(
                Calisan.tc_no == calisan_bilgileri["tc_no"]
            ).first()
            
            if mevcut_calisan:
                print("Bu TC numarası zaten kayıtlı!")
                return False
            
            # Departman kontrolü
            departman = session.query(Departman).filter(
                Departman.id == calisan_bilgileri["departman_id"]
            ).first()
            
            if not departman:
                print("Geçersiz departman ID!")
                return False
            
            # Yeni çalışan oluştur
            yeni_calisan = Calisan(**calisan_bilgileri)
            session.add(yeni_calisan)
            session.commit()
            
            self._islem_kaydet(f"Yeni çalışan eklendi: {calisan_bilgileri['ad']} {calisan_bilgileri['soyad']}")
            print(f"Çalışan '{calisan_bilgileri['ad']} {calisan_bilgileri['soyad']}' başarıyla eklendi!")
            return True
            
        except Exception as e:
            session.rollback()
            print(f"Çalışan eklenirken hata: {e}")
            return False
        finally:
            session.close()
    
    def izin_onayla(self, izin_id, onay_durumu):
        """İzin talebini onaylar veya reddeder"""
        if not self.yetki_kontrol("izin_yonetimi"):
            print("Bu işlem için yetkiniz bulunmuyor!")
            return False
        
        session = SessionLocal()
        try:
            izin = session.query(Izin).filter(Izin.id == izin_id).first()
            
            if not izin:
                print("İzin bulunamadı!")
                return False
            
            izin.durum = "onaylandi" if onay_durumu else "reddedildi"
            izin.onay_tarihi = datetime.now()
            
            # Onaylayan kullanıcı ID'sini al
            kullanici = session.query(Kullanici).filter(
                Kullanici.kullanici_adi == self._kullanici_adi
            ).first()
            izin.onaylayan_id = kullanici.id if kullanici else None
            
            session.commit()
            
            durum_metni = "onaylandı" if onay_durumu else "reddedildi"
            self._islem_kaydet(f"İzin talebi {durum_metni}: ID {izin_id}")
            print(f"İzin talebi {durum_metni}!")
            return True
            
        except Exception as e:
            session.rollback()
            print(f"İzin onaylanırken hata: {e}")
            return False
        finally:
            session.close()

class StandartKullanici(KullaniciBase):
    """
    Standart kullanıcı sınıfı - sınırlı yetki
    KullanıcıBase sınıfından kalıtım alır
    """
    
    def __init__(self, kullanici_adi, sifre):
        super().__init__(kullanici_adi, sifre, "standart")
        self._yetkiler = [
            "kendi_bilgilerini_gorme", "izin_talebi", "kendi_raporlarini_gorme"
        ]
    
    def menu_goster(self):
        """Standart kullanıcı için menü gösterir"""
        print("\n" + "="*50)
        print("KULLANICI PANELİ")
        print("="*50)
        print("1. Kendi Bilgilerimi Görüntüle")
        print("2. İzin Talebi Oluştur")
        print("3. İzin Geçmişim")
        print("4. Maaş Bilgilerim")
        print("5. Performans Değerlendirmelerim")
        print("0. Çıkış")
        print("="*50)
    
    def yetki_kontrol(self, islem):
        """Standart kullanıcı yetkilerini kontrol eder"""
        return islem in self._yetkiler
    
    def kendi_bilgilerini_goster(self):
        """Kendi bilgilerini gösterir"""
        if not self.yetki_kontrol("kendi_bilgilerini_gorme"):
            print("Bu işlem için yetkiniz bulunmuyor!")
            return
        
        session = SessionLocal()
        try:
            kullanici = session.query(Kullanici).filter(
                Kullanici.kullanici_adi == self._kullanici_adi
            ).first()
            
            if kullanici and kullanici.profil:
                profil = kullanici.profil
                print("\n" + "-"*50)
                print("KİŞİSEL BİLGİLER")
                print("-"*50)
                print(f"Ad Soyad: {profil.ad} {profil.soyad}")
                print(f"Email: {profil.email}")
                print(f"Telefon: {profil.telefon}")
                print(f"Adres: {profil.adres}")
                print(f"Rol: {kullanici.rol}")
                print("-"*50)
            
        except Exception as e:
            print(f"Bilgiler gösterilirken hata: {e}")
        finally:
            session.close()
    
    def izin_talebi_olustur(self, izin_bilgileri):
        """İzin talebi oluşturur"""
        if not self.yetki_kontrol("izin_talebi"):
            print("Bu işlem için yetkiniz bulunmuyor!")
            return False
        
        session = SessionLocal()
        try:
            # Kullanıcı ID'sini al
            kullanici = session.query(Kullanici).filter(
                Kullanici.kullanici_adi == self._kullanici_adi
            ).first()
            
            if not kullanici:
                print("Kullanıcı bulunamadı!")
                return False
            
            # Çalışan bilgilerini al
            calisan = session.query(Calisan).filter(
                Calisan.email == kullanici.profil.email
            ).first()
            
            if not calisan:
                print("Çalışan kaydı bulunamadı!")
                return False
            
            # İzin talebi oluştur
            izin_talebi = Izin(
                calisan_id=calisan.id,
                izin_tipi=izin_bilgileri["izin_tipi"],
                baslangic_tarihi=izin_bilgileri["baslangic_tarihi"],
                bitis_tarihi=izin_bilgileri["bitis_tarihi"],
                gun_sayisi=izin_bilgileri["gun_sayisi"],
                sebep=izin_bilgileri["sebep"]
            )
            
            session.add(izin_talebi)
            session.commit()
            
            self._islem_kaydet(f"İzin talebi oluşturuldu: {izin_bilgileri['izin_tipi']}")
            print("İzin talebiniz başarıyla oluşturuldu!")
            return True
            
        except Exception as e:
            session.rollback()
            print(f"İzin talebi oluşturulurken hata: {e}")
            return False
        finally:
            session.close()

class KullaniciFabrikasi:
    """
    Kullanıcı fabrika sınıfı - Factory Pattern
    Kullanıcı tipine göre uygun sınıfı oluşturur
    """
    
    @staticmethod
    def kullanici_olustur(kullanici_adi, sifre, rol):
        """
        Kullanıcı tipine göre uygun sınıfı oluşturur
        Çok biçimlilik prensibi uygulanmıştır
        """
        if rol == "admin":
            return AdminKullanici(kullanici_adi, sifre)
        elif rol == "hr_uzmani":
            return HRUzmanKullanici(kullanici_adi, sifre)
        elif rol == "standart":
            return StandartKullanici(kullanici_adi, sifre)
        else:
            raise ValueError(f"Geçersiz kullanıcı rolü: {rol}")

class KimlikDogrulama:
    """
    Kimlik doğrulama sınıfı
    Singleton pattern kullanır
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(KimlikDogrulama, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.initialized = True
            self._aktif_kullanici = None
    
    def giris_yap(self, kullanici_adi, sifre):
        """
        Kullanıcı girişi yapar
        Veritabanından kullanıcı bilgilerini kontrol eder
        """
        session = SessionLocal()
        try:
            kullanici = session.query(Kullanici).filter(
                Kullanici.kullanici_adi == kullanici_adi,
                Kullanici.aktif == True
            ).first()
            
            if kullanici and kullanici.sifre_kontrol(sifre):
                # Kullanıcı tipine göre uygun sınıfı oluştur
                self._aktif_kullanici = KullaniciFabrikasi.kullanici_olustur(
                    kullanici.kullanici_adi, sifre, kullanici.rol
                )
                self._aktif_kullanici.giris_yap()
                return self._aktif_kullanici
            else:
                return None
                
        except Exception as e:
            print(f"Giriş yapılırken hata: {e}")
            return None
        finally:
            session.close()
    
    def cikis_yap(self):
        """Kullanıcı çıkışı yapar"""
        if self._aktif_kullanici:
            self._aktif_kullanici.cikis_yap()
            self._aktif_kullanici = None
    
    def aktif_kullanici(self):
        """Aktif kullanıcıyı döndürür"""
        return self._aktif_kullanici
    
    def kullanici_kayit(self, kullanici_adi, sifre, rol, profil_bilgileri):
        """
        Yeni kullanıcı kaydı oluşturur
        Sadece admin kullanıcıları yeni kullanıcı oluşturabilir
        """
        if not self._aktif_kullanici or not isinstance(self._aktif_kullanici, AdminKullanici):
            print("Sadece admin kullanıcıları yeni kullanıcı oluşturabilir!")
            return False
        
        return self._aktif_kullanici.kullanici_olustur(kullanici_adi, sifre, rol, profil_bilgileri)

if __name__ == "__main__":
    # Test kodu
    print("Kullanıcı yönetimi modülü yüklendi.")
