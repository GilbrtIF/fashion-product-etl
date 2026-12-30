# Panduan Penggunaan Fashion Product ETL

## 1. Persiapan

Software yang diperlukan:

- Python 3.12
- PostgreSQL
- Visual Studio Code (opsional)
- Akun Google untuk integrasi Google Sheets

Buka Command Prompt pada direktori proyek.

## 2. Instalasi Environment

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

## 3. Menjalankan ETL ke CSV

```cmd
python main.py
```

Hasil akan disimpan ke file products.csv.

## 4. Konfigurasi PostgreSQL

Buat database bernama fashion_etl:

```cmd
psql -h localhost -p 5432 -U postgres -d postgres -c "CREATE DATABASE fashion_etl;"
```

Sesuaikan nama pengguna dan konfigurasi koneksi
dengan PostgreSQL yang digunakan.

```cmd
set "ETL_DSN=host=localhost port=5432 dbname=fashion_etl user=postgres"
```

Jalankan pipeline dengan password yang dimasukkan
melalui prompt lokal:

```cmd
python -c "import os,getpass,subprocess,sys; os.environ['PGPASSWORD']=getpass.getpass('Password PostgreSQL: '); sys.exit(subprocess.call([sys.executable,'main.py','--postgres']))"
```

Tabel fashion_products akan dibuat secara otomatis.

## 5. Konfigurasi Google Sheets dengan OAuth 2.0

1. Buat project di Google Cloud Console.
2. Aktifkan Google Sheets API.
3. Konfigurasi Google Auth Platform.
4. Tambahkan akun Google sebagai Test User jika menggunakan
   mode External dan Testing.
5. Buat OAuth Client dengan tipe Desktop app.
6. Unduh file kredensial JSON.
7. Simpan kredensial di luar direktori repositori.
8. Buat spreadsheet Google Sheets dengan tab Products.
9. Pastikan tersedia minimal 1.001 baris dan 7 kolom.

Contoh lokasi penyimpanan kredensial:

D:\Secrets\fashion-product-etl\google-oauth-client.json

Atur environment variable:

```cmd
set "ETL_SHEETS_AUTH=oauth"
set "GOOGLE_APPLICATION_CREDENTIALS=D:\Secrets\fashion-product-etl\google-oauth-client.json"
set "SHEET_ID=ID_SPREADSHEET"
```

Ganti ID_SPREADSHEET dengan ID spreadsheet yang digunakan.

Pada eksekusi pertama, pengguna akan diminta memberikan
izin akses Google Sheets melalui browser.

Token autentikasi akan tersimpan di direktori kredensial.
Autentikasi ulang mungkin diperlukan ketika token kedaluwarsa.

Service Account juga didukung apabila kebijakan Google Cloud
mengizinkannya. Gunakan kredensial Service Account yang sah
dan bagikan akses Editor ke spreadsheet.

## 6. Menjalankan Seluruh Pipeline

Pastikan konfigurasi PostgreSQL dan Google Sheets telah diatur.

```cmd
python -c "import os,getpass,subprocess,sys; os.environ['PGPASSWORD']=getpass.getpass('Password PostgreSQL: '); sys.exit(subprocess.call([sys.executable,'main.py','--postgres','--sheets']))"
```

Contoh hasil pengujian:

```text
Mentah: 1000 | Bersih: 867 | Dibuang: 133
CSV tersimpan
PostgreSQL tersimpan
Google Sheets tersimpan
```

Pipeline mengganti isi tabel fashion_products dan area data
kolom A hingga G pada tab Products.

Gunakan database dan spreadsheet khusus proyek.
Jika satu tujuan gagal, penyimpanan yang telah berhasil
sebelumnya tidak otomatis dibatalkan.

## 7. Validasi Hasil

PostgreSQL:

```sql
SELECT COUNT(*) AS total,
       COUNT(extracted_at) AS with_timestamp
FROM fashion_products;
```

Google Sheets:

Buat tab Validation dan gunakan rumus:

```excel
=COUNTA(Products!A2:A)
```

Pastikan jumlah data pada setiap tujuan penyimpanan sama
dengan CSV dari eksekusi pipeline yang sama.

## 8. Unit Testing

```cmd
python -m pytest tests -q --cov=utils --cov=main --cov-report=term-missing --cov-fail-under=80
```

Hasil pengujian terakhir:

- 33 pengujian berhasil
- Code coverage 92,17%
- Waktu pengujian 2,20 detik

## 9. Keamanan

- Jangan menyimpan password PostgreSQL di dalam source code.
- Jangan mengunggah OAuth Client JSON ke GitHub.
- Jangan mengunggah token autentikasi Google.
- Jangan mengunggah kredensial Service Account.
- Selalu periksa file yang akan dimasukkan ke version control.

Environment variable yang dibuat menggunakan perintah set
berlaku selama sesi Command Prompt masih aktif.
