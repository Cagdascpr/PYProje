# UML ve ER Diagramları

## Entity-Relationship (ER) Diagramı

```
┌─────────────────┐    ┌─────────────────┐
│   KULLANICILAR  │    │ KULLANICI_PROFİL│
│                 │    │                 │
│ id (PK)         │◄───┤ id (PK)         │
│ kullanici_adi   │    │ kullanici_id (FK)│
│ sifre_hash      │    │ ad              │
│ rol             │    │ soyad           │
│ olusturma_tarihi│    │ email           │
│ aktif           │    │ telefon         │
└─────────────────┘    │ adres           │
         │              │ dogum_tarihi     │
         │              └─────────────────┘
         │
         │ 1:N
         ▼
┌─────────────────┐
│  ISLEM_KAYITLARI│
│                 │
│ id (PK)         │
│ kullanici_id (FK)│
│ islem_tipi      │
│ islem_aciklamasi│
│ tarih_saat      │
│ ip_adresi       │
└─────────────────┘

┌─────────────────┐    ┌─────────────────┐
│   DEPARTMANLAR  │    │    CALISANLAR   │
│                 │    │                 │
│ id (PK)         │◄───┤ id (PK)         │
│ ad              │    │ tc_no           │
│ aciklama        │    │ ad              │
│ butce           │    │ soyad           │
│ olusturma_tarihi│    │ email           │
└─────────────────┘    │ telefon         │
         │              │ adres           │
         │ 1:N          │ dogum_tarihi    │
         │              │ ise_baslama_tarihi│
         │              │ pozisyon        │
         │              │ maas            │
         │              │ departman_id (FK)│
         │              │ aktif           │
         │              └─────────────────┘
         │                       │
         │                       │ 1:N
         │                       ▼
         │              ┌─────────────────┐
         │              │     IZINLER      │
         │              │                 │
         │              │ id (PK)         │
         │              │ calisan_id (FK)  │
         │              │ izin_tipi       │
         │              │ baslangic_tarihi│
         │              │ bitis_tarihi    │
         │              │ gun_sayisi      │
         │              │ sebep           │
         │              │ durum           │
         │              │ talep_tarihi    │
         │              │ onay_tarihi     │
         │              │ onaylayan_id (FK)│
         │              └─────────────────┘
         │
         │                       │ 1:N
         │                       ▼
         │              ┌─────────────────┐
         │              │  MAAS_KAYITLARI │
         │              │                 │
         │              │ id (PK)         │
         │              │ calisan_id (FK)  │
         │              │ maas_tutari     │
         │              │ prim            │
         │              │ kesinti         │
         │              │ net_maas        │
         │              │ ay              │
         │              │ yil             │
         │              │ odeme_tarihi    │
         │              │ aciklama        │
         │              └─────────────────┘
         │
         │                       │ 1:N
         │                       ▼
         │              ┌─────────────────┐
         │              │PERFORMANS_DEGERLENDIRME│
         │              │                 │
         │              │ id (PK)         │
         │              │ calisan_id (FK)  │
         │              │ degerlendirme_periyodu│
         │              │ puan            │
         │              │ hedefler        │
         │              │ basarilar       │
         │              │ gelisim_alanlari│
         │              │ degerlendiren_id (FK)│
         │              │ degerlendirme_tarihi│
         │              └─────────────────┘

┌─────────────────┐    ┌─────────────────┐
│    PROJELER     │    │ CALISAN_PROJELER│
│                 │    │ (Ara Tablo)     │
│ id (PK)         │◄───┤ calisan_id (FK) │
│ ad              │    │ proje_id (FK)   │
│ aciklama        │    │ rol             │
│ baslangic_tarihi│    │ katilim_tarihi  │
│ bitis_tarihi    │    └─────────────────┘
│ butce           │             ▲
│ durum           │             │
└─────────────────┘             │
         ▲                      │
         │                      │
         │ M:N                  │
         └──────────────────────┘
```

## UML Class Diagramı

```
┌─────────────────────────────────────────────────────────────┐
│                    KullaniciBase (ABC)                     │
│                                                             │
│ # _kullanici_adi: str                                       │
│ # _sifre: str                                              │
│ # _rol: str                                                 │
│ # _giris_tarihi: datetime                                   │
│ # _aktif: bool                                              │
│                                                             │
│ + kullanici_adi: str (property)                            │
│ + rol: str (property)                                      │
│ + aktif: bool (property)                                    │
│ + giris_yap(): void                                         │
│ + cikis_yap(): void                                         │
│ - _islem_kaydet(islem_aciklamasi: str): void               │
│ + menu_goster(): void (abstract)                           │
│ + yetki_kontrol(islem: str): bool (abstract)               │
└─────────────────────────────────────────────────────────────┘
                                ▲
                                │
                    ┌───────────┼───────────┐
                    │           │           │
                    ▼           ▼           ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ AdminKullanici  │ │HRUzmanKullanici│ │StandartKullanici│
│                 │ │                 │ │                 │
│ - _yetkiler: list│ │ - _yetkiler: list│ │ - _yetkiler: list│
│                 │ │                 │ │                 │
│ + menu_goster() │ │ + menu_goster() │ │ + menu_goster() │
│ + yetki_kontrol()│ │ + yetki_kontrol()│ │ + yetki_kontrol()│
│ + kullanici_olustur()│ │ + calisan_ekle()│ │ + kendi_bilgilerini_goster()│
│ + kullanici_listele()│ │ + izin_onayla()│ │ + izin_talebi_olustur()│
└─────────────────┘ └─────────────────┘ └─────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                 KullaniciFabrikasi                         │
│                                                             │
│ + kullanici_olustur(kullanici_adi: str,                   │
│                     sifre: str, rol: str): KullaniciBase   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                 KimlikDogrulama                           │
│                                                             │
│ - _instance: KimlikDogrulama                               │
│ - _aktif_kullanici: KullaniciBase                         │
│                                                             │
│ + giris_yap(kullanici_adi: str, sifre: str): KullaniciBase│
│ + cikis_yap(): void                                        │
│ + aktif_kullanici(): KullaniciBase                         │
│ + kullanici_kayit(): bool                                 │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                 VeritabaniYoneticisi                      │
│                                                             │
│ - _instance: VeritabaniYoneticisi                         │
│ - session: Session                                         │
│                                                             │
│ + get_session(): Session                                    │
│ + close_session(): void                                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                 RaporOlusturucu                           │
│                                                             │
│ - session: Session                                         │
│ - rapor_dizini: str                                        │
│                                                             │
│ + calisan_raporu(departman_id: int): void                 │
│ + izin_raporu(): void                                      │
│ + maas_raporu(): void                                      │
│ + performans_raporu(): void                               │
│ + genel_istatistik_raporu(): void                         │
│ + rapor_listesi(): void                                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                 DosyaYoneticisi                           │
│                                                             │
│ - _instance: DosyaYoneticisi                              │
│ - session: Session                                         │
│ - upload_dizini: str                                       │
│ - export_dizini: str                                       │
│                                                             │
│ + dosya_yukle(): str                                       │
│ + calisan_excel_export(): str                              │
│ + calisan_csv_export(): str                                │
│ + calisan_excel_import(): bool                             │
│ + izin_excel_export(): str                                 │
│ + maas_excel_export(): str                                 │
│ + json_export(): str                                       │
│ + dosya_listesi(): void                                    │
│ + dosya_sil(): bool                                        │
│ + dizin_temizle(): bool                                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                     HRSistem                              │
│                                                             │
│ - _instance: HRSistem                                       │
│ - kimlik_dogrulama: KimlikDogrulama                        │
│ - aktif_kullanici: KullaniciBase                           │
│                                                             │
│ + sistem_baslat(): void                                   │
│ + giris_ekrani(): void                                     │
│ + kullanici_giris(): void                                  │
│ + kullanici_kayit(): void                                  │
│ + sistem_hakkinda(): void                                  │
│ + ana_menu(): void                                         │
│ + admin_islemleri(): void                                  │
│ + hr_islemleri(): void                                     │
│ + standart_islemleri(): void                               │
│ + cikis_yap(): void                                        │
└─────────────────────────────────────────────────────────────┘
```

## İlişki Türleri Açıklaması

### One-to-One (1:1)
- **Kullanıcı ↔ Kullanıcı Profili**: Her kullanıcının tek bir profili vardır.

### One-to-Many (1:N)
- **Departman → Çalışanlar**: Bir departmanda birden fazla çalışan olabilir.
- **Çalışan → İzinler**: Bir çalışanın birden fazla izin talebi olabilir.
- **Çalışan → Maaş Kayıtları**: Bir çalışanın birden fazla maaş kaydı olabilir.
- **Çalışan → Performans Değerlendirmeleri**: Bir çalışanın birden fazla performans değerlendirmesi olabilir.
- **Kullanıcı → İşlem Kayıtları**: Bir kullanıcının birden fazla işlem kaydı olabilir.

### Many-to-Many (M:N)
- **Çalışan ↔ Projeler**: Bir çalışan birden fazla projede çalışabilir, bir projede birden fazla çalışan olabilir.

## Nesne Yönelimli Programlama Prensipleri

### 1. Soyut Sınıflar (Abstract Classes)
- `KullaniciBase` sınıfı ABC kullanarak soyut sınıf olarak tanımlanmıştır.
- `menu_goster()` ve `yetki_kontrol()` metodları soyut metodlardır.

### 2. Kapsülleme (Encapsulation)
- Tüm sınıflarda private (`_`) ve protected (`#`) üyeler kullanılmıştır.
- Property'ler ile kontrollü erişim sağlanmıştır.

### 3. Çok Biçimlilik (Polymorphism)
- `KullaniciFabrikasi` sınıfı farklı kullanıcı tiplerini oluşturur.
- Her kullanıcı tipi kendi `menu_goster()` ve `yetki_kontrol()` metodlarını implement eder.

### 4. Kalıtım (Inheritance)
- `AdminKullanici`, `HRUzmanKullanici`, `StandartKullanici` sınıfları `KullaniciBase`'den kalıtım alır.

### 5. Singleton Pattern
- `VeritabaniYoneticisi`, `KimlikDogrulama`, `DosyaYoneticisi`, `HRSistem` sınıfları Singleton pattern kullanır.

### 6. Factory Pattern
- `KullaniciFabrikasi` sınıfı Factory pattern kullanarak kullanıcı nesneleri oluşturur.
