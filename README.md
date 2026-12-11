# INVENTORYKU

**Sistem Informasi Manajemen Inventory Barang** — proyek individu Praktikum Rekayasa Perangkat Lunak, Pertemuan 7–8.

![Dashboard INVENTORYKU](screenshots/Dahboard%20Admin.png)

## Deskripsi

INVENTORYKU adalah website berbasis Python dan Django untuk membantu pengelolaan persediaan barang. Aplikasi menyediakan pencatatan kategori dan barang, pengajuan transaksi stok, persetujuan transaksi, serta laporan inventory. Pembagian akses antara Admin dan Petugas Gudang mendukung pengelolaan stok yang lebih terkontrol.

## Fitur utama

- Autentikasi pengguna: login dan logout.
- Dashboard: jumlah barang, total stok, kategori, stok menipis, dan transaksi.
- CRUD barang dan kategori: tambah, lihat, ubah, dan hapus data dengan pembatasan penghapusan apabila data masih terkait dengan data lain.
- Pengajuan barang masuk dan barang keluar.
- Persetujuan atau penolakan pengajuan oleh Admin; stok berubah setelah transaksi disetujui.
- Validasi stok saat barang keluar dan pencegahan pemrosesan ulang transaksi.
- Riwayat transaksi dan filter status.
- Laporan transaksi yang disetujui dan ekspor CSV.
- Pengelolaan akun, status aktif pengguna, dan profil.

Pada versi website yang didemonstrasikan, halaman transaksi juga menampilkan tombol **Setujui Semua Pengajuan**.

## Hak akses

| Fitur | Admin | Petugas Gudang |
| --- | --- | --- |
| Login, logout, dashboard, profil | Ya | Ya |
| Melihat barang dan kategori | Ya | Ya |
| Tambah, ubah, hapus barang dan kategori | Ya | Tidak |
| Mengajukan transaksi stok | Ya | Ya |
| Melihat riwayat transaksi | Semua pengajuan | Pengajuan sendiri |
| Menyetujui atau menolak transaksi | Ya | Tidak |
| Laporan dan ekspor CSV | Ya | Tidak |
| Manajemen pengguna | Ya | Tidak |

## Teknologi

| Komponen | Teknologi |
| --- | --- |
| Bahasa | Python 3.10+ |
| Framework | Django 5.1 atau 5.2 (sesuai `requirements.txt`) |
| Database | SQLite |
| Antarmuka | Django Templates, HTML, CSS, JavaScript, Bootstrap 5 |
| Pengujian | Django TestCase |

## Struktur project

```text
inventoryku/
├── config/                      # Konfigurasi Django dan URL utama
├── inventory/
│   ├── management/commands/     # setup_roles dan seed_demo
│   ├── migrations/              # Migrasi database
│   ├── models.py                # Model data
│   ├── forms.py                 # Formulir
│   ├── views.py                 # Logika halaman
│   ├── services.py              # Logika pemrosesan transaksi
│   ├── urls.py                  # Rute aplikasi
│   └── tests.py                 # Pengujian otomatis
├── static/                      # CSS dan JavaScript
├── templates/                   # Template halaman
├── screenshots/                 # Dokumentasi visual
├── docs/
│   └── pengujian.md             # Dokumentasi pengujian
├── .gitignore
├── manage.py
├── README.md
└── requirements.txt
```

## Cara menjalankan website (Windows CMD)

### 1. Siapkan project

Clone repository ini melalui GitHub atau unduh ZIP repository dan ekstrak. Buka CMD pada folder yang berisi `manage.py`.

### 2. Siapkan virtual environment dan library

```cmd
python -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Jika virtual environment sudah tersedia, cukup aktifkan `venv`.

### 3. Siapkan database

```cmd
python manage.py migrate
python manage.py setup_roles
```

Jika file migrasi awal aplikasi `inventory` belum tersedia, jalankan `python manage.py makemigrations inventory` sebelum `python manage.py migrate`. File migrasi hasil pembuatan perlu disertakan di repository.

### 4. Buat akun administrator

```cmd
python manage.py createsuperuser
```

Gunakan username dan kata sandi yang dibuat saat menjalankan perintah tersebut. Jika akun admin sudah tersedia, langkah ini dapat dilewati.

### 5. Isi data demo (opsional)

```cmd
python manage.py seed_demo
```

Perintah ini menyiapkan kategori, barang, transaksi contoh, dan akun Petugas Gudang demo. Jalankan setelah tersedia akun admin aktif. Informasi akun demo ditampilkan di terminal; gunakan hanya untuk pengujian lokal. Akun yang sudah ada tidak otomatis direset kata sandinya. Untuk penggunaan non-demo, gunakan kata sandi yang kuat dan unik.

### 6. Jalankan server

```cmd
python manage.py runserver
```

- Website: http://127.0.0.1:8000/
- Django Administration: http://127.0.0.1:8000/django-admin/

Untuk menambahkan akun Petugas Gudang melalui website, masuk sebagai Admin, buka **Pengguna → Tambah Pengguna**, lalu pilih peran Petugas Gudang.

## Alur transaksi stok

1. Pengguna mengajukan transaksi barang masuk atau keluar.
2. Transaksi berstatus **Menunggu Persetujuan**. Stok belum berubah.
3. Admin memeriksa pengajuan dan memilih keputusan.
4. Jika disetujui, sistem memvalidasi pengajuan dan memperbarui stok sesuai jenis serta jumlah transaksi.
5. Jika ditolak, stok tidak berubah.
6. Transaksi yang sudah diproses tidak dapat diproses ulang melalui alur persetujuan individual.

## Database

Aplikasi menggunakan database SQLite. Model utama:

| Model | Keterangan |
| --- | --- |
| `Kategori` | Informasi kategori barang. |
| `Barang` | Kode, nama, kategori, satuan, stok, batas minimum, dan deskripsi barang. |
| `TransaksiStok` | Jenis, jumlah, status, pengaju, pemroses, dan riwayat perubahan stok. |
| `User` dan `Group` | Autentikasi dan pembagian peran menggunakan model bawaan Django. |

Setiap barang memiliki satu kategori, sedangkan satu barang dapat memiliki beberapa transaksi stok. Penghapusan kategori dan barang yang masih direferensikan dibatasi untuk menjaga integritas data.

## Pengujian

Jalankan:

```cmd
python manage.py check
python manage.py test
```

Berdasarkan hasil pengujian aktual pada 11 Desember 2026 yang didokumentasikan dalam screenshot CMD:

| Pemeriksaan | Hasil |
| --- | --- |
| Django system check | Tidak ditemukan masalah (0 silenced) |
| Jumlah pengujian otomatis | 3 |
| Pengujian lulus | 3 |
| Pengujian gagal/error | 0 |
| Durasi | 1.152 detik |
| Status | OK |

Hasil ini menunjukkan bahwa tiga pengujian otomatis berhasil, bukan jaminan bahwa seluruh fitur bebas dari bug. Rincian pengujian dan skenario pemeriksaan manual tersedia pada [Dokumentasi Pengujian](docs/pengujian.md).

## Screenshot website

Dokumentasi berikut diambil dari website INVENTORYKU yang dijalankan secara lokal.

| Halaman | Keterangan | Screenshot |
| --- | --- | --- |
| Login | Autentikasi pengguna sebelum mengakses sistem. | [Lihat](screenshots/Login.png) |
| Dashboard admin | Ringkasan jumlah barang, stok, kategori, dan transaksi. | [Lihat](screenshots/Dahboard%20Admin.png) |
| Daftar barang | Daftar barang, pencarian, status stok, dan aksi pengelolaan. | [Lihat](screenshots/Daftar%20Barang.png) |
| Tambah barang | Formulir penambahan data barang. | [Lihat](screenshots/Form%20Tambah%20Barang.png) |
| Edit barang | Formulir perubahan data barang. | [Lihat](screenshots/Form%20Edit%20Barang.png) |
| Daftar kategori | Pengelolaan kategori barang. | [Lihat](screenshots/Daftar%20Kategori.png) |
| Transaksi stok | Riwayat barang masuk dan keluar, filter status, dan aksi transaksi. | [Lihat](screenshots/Transaksi%20Stok%20Barang.png) |
| Persetujuan transaksi | Pemeriksaan pengajuan serta pilihan persetujuan atau penolakan. | [Lihat](screenshots/Persetujuan.png) |
| Laporan inventory | Ringkasan transaksi yang disetujui dan ekspor CSV. | [Lihat](screenshots/Laporan%20Inventory.png) |
| Manajemen pengguna | Pengelolaan akun dan status pengguna. | [Lihat](screenshots/Manajemen%20Pengguna.png) |
| Dashboard petugas gudang | Dashboard dengan akses sesuai peran petugas. | [Lihat](screenshots/Petugas%20Gudang.png) |
| Profil pengguna | Informasi profil akun yang sedang login. | [Lihat](screenshots/Profil.png) |
| Hasil pengujian | Pemeriksaan sistem dan tiga pengujian otomatis yang lulus. | [Lihat](screenshots/Hasil%20Pengujian%20CMD.png) |

### Login

![Halaman login](screenshots/Login.png)

### Daftar barang

![Daftar barang](screenshots/Daftar%20Barang.png)

### Transaksi stok

![Transaksi stok](screenshots/Transaksi%20Stok%20Barang.png)

### Persetujuan transaksi

![Persetujuan transaksi](screenshots/Persetujuan.png)

### Laporan inventory

![Laporan inventory](screenshots/Laporan%20Inventory.png)

### Bukti pengujian

![Hasil pengujian CMD](screenshots/Hasil%20Pengujian%20CMD.png)

## Catatan

- Website dijalankan secara lokal untuk keperluan praktikum dan demonstrasi; tidak memerlukan hosting.
- Database lokal, virtual environment, cache Python, dan berkas konfigurasi rahasia tidak perlu diunggah.
- Bootstrap dan Bootstrap Icons dimuat melalui CDN sehingga koneksi internet dibutuhkan untuk menampilkan library tersebut.
- Konfigurasi awal ditujukan untuk pengembangan lokal. Sebelum penggunaan produksi, gunakan `SECRET_KEY` yang aman, atur `DEBUG=False`, konfigurasi host dan keamanan, serta nonaktifkan akun demo.
