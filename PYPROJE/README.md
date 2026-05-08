# İnsan Kaynakları Yönetim Sistemi

Bu proje, bir şirketin insan kaynakları işlemlerini  için ve  yapay zeka ile yapılmış bir Python uygulamasıdır.

## Özellikler

- **Kullanıcı Yönetimi**: Admin, HR Uzmanı ve Standart Kullanıcı rolleri
- **Çalışan Yönetimi**: Çalışan kayıtları, bilgi güncelleme
- **Departman Yönetimi**: Departman oluşturma ve yönetimi
- **İzin Takibi**: İzin talepleri ve onay süreçleri
- **Maaş Yönetimi**: Maaş kayıtları ve hesaplamalar
- **Performans Değerlendirmeleri**: Çalışan performans takibi
- **Raporlama**: Grafik destekli raporlar ve PDF çıktıları


## Varsayılan Admin Hesabı
- Kullanıcı Adı: admin
- Şifre: admin123

## Proje Yapısı

- `main.py`: Ana program dosyası
- `veritabani.py`: Veritabanı işlemleri ve SQLAlchemy modelleri
- `kullanici.py`: Kullanıcı sınıfları ve kimlik doğrulama
- `raporlama.py`: Raporlama ve grafik işlemleri
- `dosya_islemleri.py`: Dosya yükleme/kaydetme işlemleri
- `admin_panel.py`: Admin yönetim paneli
- `hr_sistem.py`: HR işlemleri ve çalışan yönetimi

## Teknik Özellikler

- SQLAlchemy ORM kullanımı
- Nesne yönelimli programlama prensipleri
- Modüler yapı
- Veritabanı ilişkileri (One-to-One, One-to-Many, Many-to-Many)
- Grafik destekli raporlar
- Dosya işlemleri
- Güvenli şifre hashleme


