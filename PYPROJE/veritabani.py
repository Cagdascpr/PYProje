"""
Veritabanı İşlemleri Modülü

Bu modül SQLAlchemy ORM kullanarak veritabanı işlemlerini yönetir.
Tüm veritabanı modelleri ve ilişkileri burada tanımlanmıştır.

İlişki Türleri:
- One-to-One: Kullanıcı -> Profil
- One-to-Many: Departman -> Çalışanlar, Çalışan -> İzinler
- Many-to-Many: Çalışan -> Projeler
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, date
import bcrypt
import os

# Veritabanı bağlantısı için engine oluşturma
DATABASE_URL = "sqlite:///hr_sistem.db"
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class VeritabaniYoneticisi:
    """
    Veritabanı işlemlerini yöneten ana sınıf
    Singleton pattern kullanarak tek bir instance sağlar
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VeritabaniYoneticisi, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.initialized = True
            self.session = SessionLocal()
    
    def get_session(self):
        """Veritabanı session'ını döndürür"""
        return self.session
    
    def close_session(self):
        """Session'ı kapatır"""
        self.session.close()

# Kullanıcı Tablosu (One-to-One ilişki için)
class Kullanici(Base):
    """
    Sistem kullanıcılarını temsil eden tablo
    Admin, HR Uzmanı ve Standart Kullanıcı rolleri için kullanılır
    """
    __tablename__ = "kullanicilar"
    
    id = Column(Integer, primary_key=True, index=True)
    kullanici_adi = Column(String(50), unique=True, index=True, nullable=False)
    sifre_hash = Column(String(255), nullable=False)
    rol = Column(String(20), nullable=False)  # admin, hr_uzmani, standart
    olusturma_tarihi = Column(DateTime, default=datetime.utcnow)
    aktif = Column(Boolean, default=True)
    
    # One-to-One ilişki
    profil = relationship("KullaniciProfil", back_populates="kullanici", uselist=False)
    
    # One-to-Many ilişki (işlem kayıtları)
    islem_kayitlari = relationship("IslemKaydi", back_populates="kullanici")
    
    def sifre_kontrol(self, sifre):
        """Şifre kontrolü yapar"""
        return bcrypt.checkpw(sifre.encode('utf-8'), self.sifre_hash.encode('utf-8'))
    
    @staticmethod
    def sifre_hashle(sifre):
        """Şifreyi hashler"""
        return bcrypt.hashpw(sifre.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# Kullanıcı Profil Tablosu (One-to-One ilişki)
class KullaniciProfil(Base):
    """
    Kullanıcı profil bilgilerini tutan tablo
    Kullanıcı ile One-to-One ilişki kurar
    """
    __tablename__ = "kullanici_profilleri"
    
    id = Column(Integer, primary_key=True, index=True)
    kullanici_id = Column(Integer, ForeignKey("kullanicilar.id"), unique=True)
    ad = Column(String(50), nullable=False)
    soyad = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    telefon = Column(String(15))
    adres = Column(Text)
    dogum_tarihi = Column(Date)
    
    # One-to-One ilişki
    kullanici = relationship("Kullanici", back_populates="profil")

# Departman Tablosu (One-to-Many ilişki için)
class Departman(Base):
    """
    Şirket departmanlarını temsil eden tablo
    Çalışanlar ile One-to-Many ilişki kurar
    """
    __tablename__ = "departmanlar"
    
    id = Column(Integer, primary_key=True, index=True)
    ad = Column(String(100), nullable=False, unique=True)
    aciklama = Column(Text)
    butce = Column(Float, default=0.0)
    olusturma_tarihi = Column(DateTime, default=datetime.utcnow)
    
    # One-to-Many ilişki
    calisanlar = relationship("Calisan", back_populates="departman")

# Çalışan Tablosu (One-to-Many ve Many-to-Many ilişkiler için)
class Calisan(Base):
    """
    Şirket çalışanlarını temsil eden tablo
    Departman ile One-to-Many, Projeler ile Many-to-Many ilişki kurar
    """
    __tablename__ = "calisanlar"
    
    id = Column(Integer, primary_key=True, index=True)
    tc_no = Column(String(11), unique=True, nullable=False)
    ad = Column(String(50), nullable=False)
    soyad = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    telefon = Column(String(15))
    adres = Column(Text)
    dogum_tarihi = Column(Date)
    ise_baslama_tarihi = Column(Date, default=date.today)
    pozisyon = Column(String(100))
    maas = Column(Float, default=0.0)
    aktif = Column(Boolean, default=True)
    
    # Foreign Key
    departman_id = Column(Integer, ForeignKey("departmanlar.id"))
    
    # One-to-Many ilişki
    departman = relationship("Departman", back_populates="calisanlar")
    izinler = relationship("Izin", back_populates="calisan")
    maas_kayitlari = relationship("MaasKaydi", back_populates="calisan")
    performans_degerlendirmeleri = relationship("PerformansDegerlendirme", back_populates="calisan")
    
    # Many-to-Many ilişki (ara tablo ile)
    projeler = relationship("Proje", secondary="calisan_projeler", back_populates="calisanlar")

# Proje Tablosu (Many-to-Many ilişki için)
class Proje(Base):
    """
    Şirket projelerini temsil eden tablo
    Çalışanlar ile Many-to-Many ilişki kurar
    """
    __tablename__ = "projeler"
    
    id = Column(Integer, primary_key=True, index=True)
    ad = Column(String(100), nullable=False)
    aciklama = Column(Text)
    baslangic_tarihi = Column(Date)
    bitis_tarihi = Column(Date)
    butce = Column(Float, default=0.0)
    durum = Column(String(20), default="aktif")  # aktif, tamamlandi, iptal
    
    # Many-to-Many ilişki
    calisanlar = relationship("Calisan", secondary="calisan_projeler", back_populates="projeler")

# Ara Tablo (Many-to-Many ilişki için)
class CalisanProje(Base):
    """
    Çalışan-Proje Many-to-Many ilişkisini sağlayan ara tablo
    """
    __tablename__ = "calisan_projeler"
    
    calisan_id = Column(Integer, ForeignKey("calisanlar.id"), primary_key=True)
    proje_id = Column(Integer, ForeignKey("projeler.id"), primary_key=True)
    rol = Column(String(50))  # Proje lideri, Geliştirici, Tasarımcı vb.
    katilim_tarihi = Column(Date, default=date.today)

# İzin Tablosu (One-to-Many ilişki için)
class Izin(Base):
    """
    Çalışan izin taleplerini temsil eden tablo
    Çalışan ile One-to-Many ilişki kurar
    """
    __tablename__ = "izinler"
    
    id = Column(Integer, primary_key=True, index=True)
    calisan_id = Column(Integer, ForeignKey("calisanlar.id"))
    izin_tipi = Column(String(50), nullable=False)  # Yıllık, Hastalık, Doğum vb.
    baslangic_tarihi = Column(Date, nullable=False)
    bitis_tarihi = Column(Date, nullable=False)
    gun_sayisi = Column(Integer, nullable=False)
    sebep = Column(Text)
    durum = Column(String(20), default="beklemede")  # beklemede, onaylandi, reddedildi
    talep_tarihi = Column(DateTime, default=datetime.utcnow)
    onay_tarihi = Column(DateTime)
    onaylayan_id = Column(Integer, ForeignKey("kullanicilar.id"))
    
    # One-to-Many ilişki
    calisan = relationship("Calisan", back_populates="izinler")
    onaylayan = relationship("Kullanici")

# Maaş Kayıt Tablosu (One-to-Many ilişki için)
class MaasKaydi(Base):
    """
    Çalışan maaş kayıtlarını temsil eden tablo
    Çalışan ile One-to-Many ilişki kurar
    """
    __tablename__ = "maas_kayitlari"
    
    id = Column(Integer, primary_key=True, index=True)
    calisan_id = Column(Integer, ForeignKey("calisanlar.id"))
    maas_tutari = Column(Float, nullable=False)
    prim = Column(Float, default=0.0)
    kesinti = Column(Float, default=0.0)
    net_maas = Column(Float, nullable=False)
    ay = Column(Integer, nullable=False)
    yil = Column(Integer, nullable=False)
    odeme_tarihi = Column(Date)
    aciklama = Column(Text)
    
    # One-to-Many ilişki
    calisan = relationship("Calisan", back_populates="maas_kayitlari")

# Performans Değerlendirme Tablosu (One-to-Many ilişki için)
class PerformansDegerlendirme(Base):
    """
    Çalışan performans değerlendirmelerini temsil eden tablo
    Çalışan ile One-to-Many ilişki kurar
    """
    __tablename__ = "performans_degerlendirmeleri"
    
    id = Column(Integer, primary_key=True, index=True)
    calisan_id = Column(Integer, ForeignKey("calisanlar.id"))
    degerlendirme_periyodu = Column(String(50), nullable=False)  # 2024 Q1, 2024 Q2 vb.
    puan = Column(Integer, nullable=False)  # 1-100 arası
    hedefler = Column(Text)
    basarilar = Column(Text)
    gelisim_alanlari = Column(Text)
    degerlendiren_id = Column(Integer, ForeignKey("kullanicilar.id"))
    degerlendirme_tarihi = Column(DateTime, default=datetime.utcnow)
    
    # One-to-Many ilişki
    calisan = relationship("Calisan", back_populates="performans_degerlendirmeleri")
    degerlendiren = relationship("Kullanici")

# İşlem Kayıt Tablosu (One-to-Many ilişki için)
class IslemKaydi(Base):
    """
    Kullanıcıların gerçekleştirdiği işlemleri kaydeden tablo
    Kullanıcı ile One-to-Many ilişki kurar
    """
    __tablename__ = "islem_kayitlari"
    
    id = Column(Integer, primary_key=True, index=True)
    kullanici_id = Column(Integer, ForeignKey("kullanicilar.id"))
    islem_tipi = Column(String(100), nullable=False)
    islem_aciklamasi = Column(Text)
    tarih_saat = Column(DateTime, default=datetime.utcnow)
    ip_adresi = Column(String(45))  # IPv6 desteği için
    
    # One-to-Many ilişki
    kullanici = relationship("Kullanici", back_populates="islem_kayitlari")

def veritabani_olustur():
    """
    Veritabanı tablolarını oluşturur
    """
    Base.metadata.create_all(bind=engine)
    print("Veritabanı tabloları başarıyla oluşturuldu.")

def varsayilan_verileri_ekle():
    """
    Sistem için gerekli varsayılan verileri ekler
    """
    session = SessionLocal()
    
    try:
        # Admin kullanıcısı kontrolü
        admin_kullanici = session.query(Kullanici).filter(Kullanici.kullanici_adi == "admin").first()
        if not admin_kullanici:
            admin_kullanici = Kullanici(
                kullanici_adi="admin",
                sifre_hash=Kullanici.sifre_hashle("admin123"),
                rol="admin"
            )
            session.add(admin_kullanici)
            
            # Admin profili
            admin_profil = KullaniciProfil(
                kullanici_id=admin_kullanici.id,
                ad="Sistem",
                soyad="Yöneticisi",
                email="admin@sirket.com",
                telefon="0555-000-0000"
            )
            session.add(admin_profil)
        
        # Varsayılan departmanlar
        departmanlar = [
            {"ad": "İnsan Kaynakları", "aciklama": "HR işlemleri"},
            {"ad": "Bilgi İşlem", "aciklama": "IT departmanı"},
            {"ad": "Muhasebe", "aciklama": "Mali işler"},
            {"ad": "Satış", "aciklama": "Satış ve pazarlama"},
            {"ad": "Üretim", "aciklama": "Üretim departmanı"}
        ]
        
        for dept_data in departmanlar:
            mevcut_dept = session.query(Departman).filter(Departman.ad == dept_data["ad"]).first()
            if not mevcut_dept:
                departman = Departman(**dept_data)
                session.add(departman)
        
        session.commit()
        print("Varsayılan veriler başarıyla eklendi.")
        
    except Exception as e:
        session.rollback()
        print(f"Varsayılan veriler eklenirken hata oluştu: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    # Veritabanını oluştur ve varsayılan verileri ekle
    veritabani_olustur()
    varsayilan_verileri_ekle()

