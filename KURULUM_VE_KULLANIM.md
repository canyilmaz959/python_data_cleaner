# Python Data Cleaner — Kurulum ve Kullanım Kılavuzu

Bu kılavuz Windows PowerShell üzerinden kullanım örnekleri verir. Uygulama
komut satırında çalışır; GUI veya web arayüzü içermez.

## 1. Gereksinimler

- Python 3.11 veya üzeri
- CSV dosyaları için Pandas
- XLSX dosyaları için OpenPyXL

## 2. Kurulum

PowerShell'de proje klasörüne geçin:

```powershell
cd C:\path\to\python_data_cleaner
```

Tek komutla sanal ortamı oluşturup uygulama ve test bağımlılıklarını kurun:

```powershell
.\setup.ps1
```

Ardından ortamı etkinleştirin:

```powershell
.\.venv\Scripts\Activate.ps1
```

Betik Windows'ta önce `py -3` Python başlatıcısını, bulunamazsa `python`
komutunu kullanır ve Python 3.11 veya üzerini doğrular. `.venv` oluşturur ve
`pyproject.toml` üzerinden uygulama ile test bağımlılıklarını kurar. Sağlam bir
`.venv` varsa yeniden kullanır; eksik veya bozuk görünen mevcut `.venv`
klasörünü silmez ya da üzerine yazmaz.

PowerShell `setup.ps1` betiğini çalıştırmayı engelliyorsa, betiği yalnızca bu
PowerShell sürecinde geçici olarak izin vererek çalıştırabilirsiniz:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

Bu komut sistem genelindeki çalıştırma politikasını değiştirmez. Sanal ortamı
etkinleştirme betiği engellenirse, etkinleştirmeden sanal ortam Python'unu
doğrudan kullanın:

```powershell
.\.venv\Scripts\python.exe main.py --help
.\.venv\Scripts\python.exe main.py inspect examples/sample_dirty.csv
```

Kurulumu doğrulayın:

```powershell
python main.py --help
python main.py inspect examples/sample_dirty.csv
```

## 3. Temel Kullanım

Komut biçimi:

```powershell
python main.py <komut> <girdi-dosyası> [seçenekler]
```

Kullanılabilir komutlar `inspect` ve `clean`'dir. Yardım almak için:

```powershell
python main.py --help
python main.py inspect --help
python main.py clean --help
```

### Dosyayı analiz etme

`inspect` kaynak dosyayı değiştirmez ve satır/sütun sayısı, tekrarlar, boş
satır/sütunlar, eksik değerler ve sütun türleri hakkında terminal çıktısı verir:

```powershell
python main.py inspect examples/sample_dirty.csv
python main.py inspect input.xlsx
python main.py inspect input.xlsx --sheet "Orders"
python main.py inspect input.xlsx --sheet 1
```

XLSX için `--sheet` verilmezse ilk sayfa okunur. Sayfa adı veya sıfır tabanlı
sayfa indeksi kullanılabilir.

### Temizlenmiş dosya oluşturma

`clean` komutunda `--output` zorunludur. Hiçbir temizleme bayrağı verilmezse
veriler değiştirilmeden seçilen formata aktarılır:

```powershell
python main.py clean input.csv --output cleaned.csv
```

İşlemler isteğe bağlıdır; yalnızca belirtilenler uygulanır:

```powershell
# Tekrarlanan satırları kaldır ve metin boşluklarını kırp
python main.py clean input.xlsx --output cleaned.xlsx --remove-duplicates --trim-whitespace

# Sütun adlarını küçük harfli snake_case biçimine getir
python main.py clean input.csv --output cleaned.csv --normalize-columns

# Yalnızca tamamen boş satır ve sütunları kaldır
python main.py clean input.csv --output cleaned.csv --remove-empty-rows --remove-empty-columns
```

Uygulama eksik hücreleri doldurmaz, kısmen boş satırları silmez ve kullanıcı
istemeden veri türlerini dönüştürmez.

### Seçili sütunlara göre tekrar kaldırma

`--duplicate-subset` virgülle ayrılmış sütun adlarını alır. Sütun adlarını
girdideki özgün biçimleriyle verin:

```powershell
python main.py clean input.csv --output cleaned.csv `
  --normalize-columns --remove-duplicates `
  --duplicate-subset "Customer Name,Region"
```

Sütun normalleştirme ile birlikte kullanıldığında seçim, özgün sütunlardan
oluşan normalleştirilmiş adlara eşlenir. Olmayan veya aynı adı taşıyan birden
fazla sütun nedeniyle belirsiz olan seçimler hata verir.

## 4. CSV ve XLSX Seçenekleri

- Girdi ve çıktı uzantıları `.csv` veya `.xlsx` olmalıdır.
- CSV ayıracı otomatik algılanır; virgül, noktalı virgül, sekme ve pipe
  ayraçları desteklenir. Gerekirse `--separator ";"` gibi açıkça verilebilir.
- CSV kodlaması otomatik algılanır; UTF-8/UTF-8-SIG ve yaygın Windows
  kodlamaları desteklenir. Gerekirse `--encoding cp1254` gibi belirtilebilir.
- CSV çıktısı UTF-8 olarak yazılır.
- XLSX için ilk sayfa varsayılandır; farklı sayfa `--sheet` ile seçilir.
- `.xls` ve makro etkin `.xlsm` desteklenmez.

Örnek:

```powershell
python main.py inspect input.csv --separator ";" --encoding cp1254
python main.py clean input.csv --output cleaned.csv --separator ";"
```

## 5. Dry-run ve Raporlama

Dry-run temizleme adımlarının tahmini sonucunu gösterir; kaynak veya çıktı
dosyası oluşturmaz/değiştirmez:

```powershell
python main.py clean input.csv --output cleaned.csv --remove-duplicates --dry-run
```

Terminal temizleme raporu:

```powershell
python main.py clean input.csv --output cleaned.csv --remove-duplicates --report
```

JSON raporu oluşturma:

```powershell
python main.py clean input.csv --output cleaned.csv `
  --remove-duplicates --report --json-report reports/cleaning.json
```

JSON raporu ham hücre değerlerini içermez; dosya adı, sayımlar, sütun
başlıkları ve uygulanan işlemler gibi metadata içerir. JSON rapor hedefi
mevcutsa güncellenir; yanlışlıkla önemli bir dosya seçmemek için rapor yolunu
kontrol edin.

## 6. Dosya Güvenliği

- Kaynak dosya temizleme sırasında değiştirilmez; çıktı için farklı bir yol
  kullanın.
- Var olan CSV/XLSX çıktı dosyası varsayılan olarak korunur ve işlem hata verir.
- Var olan çıktı dosyasını bilerek değiştirmek için `--force-overwrite` ekleyin:

```powershell
python main.py clean input.csv --output cleaned.csv --trim-whitespace --force-overwrite
```

- Kaynak ve çıktı aynı dosyayı gösteremez. JSON rapor yolu da kaynak veya çıktı
  dosyasıyla aynı hedef olamaz.
- `--force-overwrite` kaynak dosya korumasını devre dışı bırakmaz.
- `--dry-run` ile rapor JSON dosyası yazılmaz; dosya sistemi değişikliği
  yapılmaması garanti edilir.

## 7. Demo

Sentetik CSV/XLSX senaryosu, gerçek uygulama çıktıları, terminal kayıtları ve
önce/sonra istatistikleri için:

```powershell
Get-Content .\examples\demo\README.md
```

Demo müşteri bilgisi veya gerçek kişisel veri içermez.

## 8. Testleri Çalıştırma

Test bağımlılığı kurulduktan sonra:

```powershell
python -m pytest
```

Testler geçici klasörler kullanır; demo kaynaklarını veya gerçek müşteri
dosyalarını değiştirmez.

## 9. Sınırlamalar ve Sorun Giderme

- CSV ve XLSX dosyalarının tamamı Pandas DataFrame olarak belleğe yüklenir;
  streaming/chunk işleme yoktur. Büyük dosyalarda kullanılabilir bellek önemlidir.
- Bilinmeyen uzantı, bulunmayan dosya, bozuk/boş girdi veya geçersiz XLSX sayfası
  hata verir. Hata durumunda CLI sıfırdan farklı çıkış kodu döndürür.
- `Output file already exists` hatasında farklı bir çıktı adı seçin veya
  üzerine yazma onayınız varsa `--force-overwrite` kullanın.
- `Duplicate subset column ... was not found` hatasında sütun adını girdideki
  biçimiyle kontrol edin.
- CSV sütun türleri metin dosyasından yeniden çıkarılır; aynı sayısal değer
  CSV'de `float64`, XLSX'te `int64` olarak algılanabilir. Bu tek başına sayısal
  değer kaybı anlamına gelmez.
