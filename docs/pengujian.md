# Dokumentasi Pengujian INVENTORYKU

## 1. Tujuan dan lingkungan pengujian

Pengujian dilakukan untuk memeriksa konfigurasi Django dan perilaku alur persetujuan transaksi stok. Website dijalankan pada komputer mahasiswa menggunakan Windows CMD, virtual environment Python, Django, serta database SQLite.

Tanggal pengujian yang dilaporkan: 11 Desember 2026.

Perintah:

```cmd
python manage.py check
python manage.py test
```

## 2. Hasil pengujian aktual

Berdasarkan screenshot CMD yang diambil pada komputer mahasiswa:

```text
System check identified no issues (0 silenced).
Found 3 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
...
----------------------------------------------------------------------
Ran 3 tests in 1.152s

OK
Destroying test database for alias 'default'...
```

| Indikator | Hasil |
| --- | --- |
| Pemeriksaan sistem Django | Tidak ada masalah terdeteksi |
| Jumlah tes | 3 |
| Lulus | 3 |
| Gagal/error | 0 |
| Persentase kelulusan tes yang dijalankan | 100% |
| Durasi | 1.152 detik |
| Status akhir | OK |

![Bukti pengujian](../screenshots/Hasil%20Pengujian%20CMD.png)

## 3. Skenario otomatis pada source code awal

Tiga metode berikut ditemukan dalam `inventory/tests.py` pada source code awal INVENTORYKU. Output CMD versi yang dijalankan hanya menunjukkan jumlah tes dan status akhir, tidak mencantumkan nama masing-masing metode. Oleh karena itu, detail berikut merujuk pada source code awal; cocokkan dengan `tests.py` versi terbaru apabila telah terjadi perubahan.

| ID | Metode | Kondisi dan aksi | Hasil yang diharapkan |
| --- | --- | --- | --- |
| T-01 | `test_stock_changes_only_after_approval` | Stok 10; ajukan barang keluar 3, lalu setujui. | Sebelum disetujui stok tetap 10; setelah persetujuan stok menjadi 7 dan status DISETUJUI. |
| T-02 | `test_cannot_process_twice` | Stok 10; setujui barang masuk 5, lalu coba menyetujui ulang transaksi yang sama. | Pemrosesan kedua memicu ValidationError; stok tetap 15. |
| T-03 | `test_reject_does_not_change_stock` | Stok 10; ajukan barang masuk 5, lalu tolak. | Stok tetap 10. |

Untuk menampilkan nama tes aktual dan status setiap metode:

```cmd
python manage.py test --verbosity=2
```

## 4. Dokumentasi visual

Screenshot halaman website disediakan di folder [`screenshots`](../screenshots/). Screenshot membuktikan tampilan halaman tersedia pada saat pengambilan, tetapi tidak secara mandiri membuktikan seluruh tindakan atau kondisi negatif telah diuji.

## 5. Skenario pengujian manual (checklist tambahan)

Gunakan data demo agar data utama tidak terpengaruh. Catat hasil aktual setelah menjalankan setiap langkah. Tabel ini merupakan rencana pengujian tambahan, bukan klaim bahwa skenario sudah lulus.

| ID | Skenario | Hasil yang diharapkan | Status |
| --- | --- | --- | --- |
| M-01 | Login dengan akun yang benar dan logout. | Login menuju dashboard; logout kembali ke halaman login. | Belum dicatat |
| M-02 | Login dengan kata sandi salah. | Login ditolak. | Belum dicatat |
| M-03 | Tambah, lihat, edit, dan hapus barang demo tanpa riwayat transaksi sebagai Admin. | Perubahan tersimpan dan ditampilkan. | Belum dicatat |
| M-04 | Tambah, edit, dan hapus kategori demo yang tidak digunakan. | Perubahan kategori tersimpan. | Belum dicatat |
| M-05 | Ajukan barang masuk, kemudian setujui sebagai Admin. | Stok bertambah sesuai jumlah pengajuan. | Belum dicatat |
| M-06 | Ajukan barang keluar yang jumlahnya tersedia, kemudian setujui. | Stok berkurang sesuai jumlah pengajuan. | Belum dicatat |
| M-07 | Coba menyetujui barang keluar melebihi stok. | Persetujuan ditolak; stok tidak negatif. | Belum dicatat |
| M-08 | Masuk sebagai Petugas Gudang, lalu coba akses URL tambah barang atau laporan. | Akses Admin ditolak. | Belum dicatat |
| M-09 | Buka laporan dan ekspor CSV sebagai Admin. | Laporan muncul dan CSV dapat diunduh. | Belum dicatat |
| M-10 | Uji tombol Setujui Semua Pengajuan pada versi terbaru menggunakan data demo yang valid. | Pengajuan yang memenuhi syarat diproses dan perubahan stok dapat diperiksa. | Belum dicatat |

## 6. Kesimpulan

Pemeriksaan sistem Django tidak menemukan masalah dan ketiga tes otomatis yang dijalankan memperoleh status OK. Dokumentasi screenshot menunjukkan halaman utama website dan bukti pengujian. Hasil tersebut terbatas pada pengujian yang benar-benar dijalankan; pengujian manual tambahan dan verifikasi fitur terbaru diperlukan untuk mengukur cakupan fitur yang lebih luas.
